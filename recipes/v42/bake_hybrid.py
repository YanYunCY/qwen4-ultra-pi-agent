"""Streaming low-RAM BF16 GGUF hybrid baker: yanauto_v2 (Rank-3 KSO col-norm + router-affinity)
+ os_heretic_v3 (L18-39 dense 2D LoRA, 0 routed experts) in a single FP32 pass + single BF16 round.
Peak anonymous RAM < 2.5 GiB (safe under 55 GiB cgroup).
Usage: bake_hybrid.py SRC_BF16 DST_BF16 YANAUTO_BASIS S_YAN OS_LORA S_OS_ATTN S_OS_SHEXP
"""
import gc, json, math, os, sys, time
import numpy as np
from gguf import GGUFReader
from safetensors import safe_open


def bf16_to_f32(u: np.ndarray) -> np.ndarray:
    return (u.astype(np.uint32) << 16).view(np.float32)


def f32_to_bf16(x: np.ndarray) -> np.ndarray:
    u = np.ascontiguousarray(x, np.float32).view(np.uint32)
    return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)


def fadvise_dontneed(fd: int, offset: int = 0, length: int = 0) -> None:
    try:
        os.posix_fadvise(fd, offset, length, os.POSIX_FADV_DONTNEED)
    except Exception:
        pass


def stream_copy(src: str, dst: str, buf_mb: int = 16) -> None:
    chunk = buf_mb * 1024 * 1024
    written = 0
    with open(src, "rb") as fs, open(dst, "wb") as fd:
        while True:
            buf = fs.read(chunk)
            if not buf:
                break
            fd.write(buf)
            written += len(buf)
            if written % (512 * 1024 * 1024) == 0:
                fd.flush()
                fadvise_dontneed(fs.fileno(), 0, written)
                fadvise_dontneed(fd.fileno(), 0, written)
        fd.flush()
        os.fsync(fd.fileno())
        fadvise_dontneed(fs.fileno(), 0, 0)
        fadvise_dontneed(fd.fileno(), 0, 0)


def layer_taper_factor(layer_idx: int, start_layer: int, end_layer: int, taper: float) -> float:
    if taper <= 1e-6 or end_layer - start_layer <= 2:
        return 1.0
    pos = (layer_idx - start_layer) / max(end_layer - start_layer - 1, 1)
    return (1.0 - taper) + taper * math.sin(math.pi * pos)


def project_2d(w: np.ndarray, B: np.ndarray, alpha: float, norm_mode: str) -> np.ndarray:
    w_new = w - alpha * (B @ (B.T @ w))
    if norm_mode == "col":
        old_n = np.maximum(np.linalg.norm(w, axis=0, keepdims=True), 1e-8)
        new_n = np.maximum(np.linalg.norm(w_new, axis=0, keepdims=True), 1e-8)
        w_new *= (old_n / new_n)
    elif norm_mode == "row":
        old_n = np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-8)
        new_n = np.maximum(np.linalg.norm(w_new, axis=1, keepdims=True), 1e-8)
        w_new *= (old_n / new_n)
    return w_new


def project_3d_chunked(w_bf16: np.ndarray, B: np.ndarray, alpha_vec: np.ndarray, norm_mode: str, chunk: int = 32):
    E = w_bf16.shape[0]
    out_bf16 = np.empty_like(w_bf16)
    rel_num = 0.0
    rel_den = 0.0
    for s in range(0, E, chunk):
        e = min(s + chunk, E)
        w = bf16_to_f32(w_bf16[s:e])
        a = alpha_vec[s:e, None, None]
        proj = np.einsum("hk,ehi->eki", B, w)
        delta = np.einsum("hk,eki->ehi", B, proj)
        w_new = w - a * delta
        if norm_mode == "col":
            old_n = np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-8)
            new_n = np.maximum(np.linalg.norm(w_new, axis=1, keepdims=True), 1e-8)
            w_new *= (old_n / new_n)
        elif norm_mode == "row":
            old_n = np.maximum(np.linalg.norm(w, axis=2, keepdims=True), 1e-8)
            new_n = np.maximum(np.linalg.norm(w_new, axis=2, keepdims=True), 1e-8)
            w_new *= (old_n / new_n)
        diff = w_new - w
        rel_num += float(np.sum(diff * diff))
        rel_den += float(np.sum(w * w))
        out_bf16[s:e] = f32_to_bf16(w_new)
    return out_bf16, math.sqrt(rel_num / max(rel_den, 1e-12))


def main() -> None:
    src, dst, basis_path, s_yan, os_lora_path, s_os_attn, s_os_shexp = sys.argv[1:8]
    s_yan = float(s_yan)
    s_os_attn = float(s_os_attn)
    s_os_shexp = float(s_os_shexp)
    t0 = time.time()
    stream_copy(src, dst)
    print(f"[bake_hybrid] copied in {time.time() - t0:.0f}s", flush=True)

    r_dst = GGUFReader(dst, "r")
    dst_meta = {}
    for t in r_dst.tensors:
        dst_meta[t.name] = (
            int(t.data_offset),
            int(t.n_bytes),
            tuple(np.asarray(t.data).view(np.uint16).shape) if t.tensor_type.name == "BF16" else tuple(t.data.shape),
            t.tensor_type.name,
        )
    del r_dst
    gc.collect()

    # Load yanauto basis
    yan_edits = {}
    norm_mode = "col"
    if s_yan > 0:
        with safe_open(basis_path, framework="numpy") as bf:
            params = json.loads((bf.metadata() or {})["params_json"])
            basis_tensors = {k: bf.get_tensor(k).astype(np.float32) for k in bf.keys()}
        start_layer = int(params["start_layer"])
        end_layer = int(params["end_layer"])
        alpha_attn = float(params["alpha_attn"]) * s_yan
        alpha_shared = float(params["alpha_shared"]) * s_yan
        taper = float(params["layer_taper"])
        norm_mode = str(params["norm_mode"])
        for li in range(start_layer, end_layer):
            B = basis_tensors[f"layer_{li}.basis"]
            tw = layer_taper_factor(li, start_layer, end_layer, taper)
            for nm in (f"blk.{li}.ssm_out.weight", f"blk.{li}.attn_output.weight"):
                if nm in dst_meta and abs(alpha_attn * tw) > 1e-9:
                    yan_edits[nm] = (B, alpha_attn * tw)
            shexp = f"blk.{li}.ffn_down_shexp.weight"
            if shexp in dst_meta and abs(alpha_shared * tw) > 1e-9:
                yan_edits[shexp] = (B, alpha_shared * tw)
            exps = f"blk.{li}.ffn_down_exps.weight"
            rk = f"layer_{li}.routed_alpha"
            if exps in dst_meta and rk in basis_tensors:
                avec = basis_tensors[rk] * (tw * s_yan)
                if float(np.max(np.abs(avec))) > 1e-9:
                    yan_edits[exps] = (B, avec)

    # Load OS-Software Heretic-v3 LoRA (2D only)
    r_os = GGUFReader(os_lora_path, "r")
    os_alpha = None
    for key in ("adapter.lora.alpha", "adapter.lora_alpha"):
        if key in r_os.fields:
            os_alpha = float(r_os.fields[key].parts[-1][0])
            break
    os_tmap = {t.name: t for t in r_os.tensors}
    os_sites = {k.rsplit(".lora_", 1)[0] for k in os_tmap}

    all_sites = sorted(set(yan_edits.keys()) | os_sites)
    print(
        f"[bake_hybrid] s_yan={s_yan} ({len(yan_edits)} sites) s_os_attn={s_os_attn} s_os_shexp={s_os_shexp} "
        f"({len(os_sites)} sites) union={len(all_sites)}",
        flush=True,
    )

    rels = []
    with open(dst, "r+b") as f:
        for idx, nm in enumerate(all_sites, 1):
            off, nbytes, shape, ttype = dst_meta[nm]
            assert ttype == "BF16", f"{nm}: expected BF16, got {ttype}"
            f.seek(off)
            raw = f.read(nbytes)
            assert len(raw) == nbytes
            v = np.frombuffer(raw, dtype=np.uint16).reshape(shape)

            if v.ndim == 2:
                W0 = bf16_to_f32(v)
                W = W0
                if nm in yan_edits:
                    B_y, a_y = yan_edits[nm]
                    W = project_2d(W, B_y, float(a_y), norm_mode)
                if nm in os_sites:
                    scale_os = s_os_shexp if "shexp" in nm else s_os_attn
                    if abs(scale_os) > 1e-9:
                        A = np.asarray(os_tmap[nm + ".lora_a"].data, np.float32)
                        B = np.asarray(os_tmap[nm + ".lora_b"].data, np.float32)
                        rank = A.shape[-2]
                        eff = scale_os * ((os_alpha / rank) if os_alpha is not None else 1.0)
                        W = W + eff * (B @ A)
                        del A, B
                rel = float(np.linalg.norm(W - W0) / max(float(np.linalg.norm(W0)), 1e-12))
                out_bytes = f32_to_bf16(W).tobytes()
                del W0, W
            elif v.ndim == 3:
                B_y, avec = yan_edits[nm]
                out_bf16, rel = project_3d_chunked(v, B_y, avec, norm_mode, chunk=32)
                out_bytes = out_bf16.tobytes()
                del out_bf16
            else:
                raise ValueError(f"Unsupported ndim for {nm}: {shape}")

            assert len(out_bytes) == nbytes
            f.seek(off)
            f.write(out_bytes)
            f.flush()
            fadvise_dontneed(f.fileno(), off, nbytes)
            rels.append(rel)
            del raw, v, out_bytes
            if idx % 15 == 0:
                gc.collect()
        os.fsync(f.fileno())
        fadvise_dontneed(f.fileno(), 0, 0)

    print(
        f"[bake_hybrid] DONE {len(all_sites)} tensors mean_rel_change={np.mean(rels):.5f} in {time.time() - t0:.0f}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
