"""Re-apply the AtomicChat Qwen4-35B-A3B Uncensored edit onto our BF16 GGUF (Stock + Pi-Agent LoRA merge) as an exact projection.

The AtomicChat adapter is a rank-1 LoRA per site, built on stock weights W0 as dW0 = -c * u u^T W0 (u on the residual/output side), or
dW0 = -c * W0 u u^T for token_embd (u on the hidden side). We read u from the adapter, estimate c against the target weights W
(W = W0 + small Pi-Agent delta), report how well the adapter matches that form, and write W' = W - mult * c * proj(W) in float32,
rounded once to BF16, into a copy of the source GGUF.

usage: atomic_project.py {fit,apply} --lora L.gguf --src merged_bf16.gguf [--dst out.gguf --mult 1.0 --audit a.json]
"""
import argparse, json, shutil, time
import numpy as np
from gguf import GGUFReader

def bf16_to_f32(u16): return (u16.astype(np.uint32) << 16).view(np.float32)
def f32_to_bf16(x):
    u = np.ascontiguousarray(x, dtype=np.float32).view(np.uint32)
    return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)

def w_f32(t):
    if t.tensor_type.name != "BF16": raise SystemExit(f"{t.name}: expected BF16, got {t.tensor_type.name}")
    return bf16_to_f32(np.asarray(t.data).view(np.uint16))      # numpy layout (..., out, in) / token_embd (vocab, hidden)

def fit(W, A, B):
    """W (..., O, I); A (..., 1, I) and B (..., O, 1), or token_embd A (vocab, 1) and B (hidden, 1). Returns axis, u, c, residual."""
    A = np.asarray(A, np.float32); B = np.asarray(B, np.float32)
    if A.ndim >= 2 and A.shape[-2] == 1 and A.shape[-1] == W.shape[-1] and B.shape[-2] == W.shape[-2]:
        a = A[..., 0, :]; b = B[..., :, 0]                       # dW = b a^T, b on output side
        beta = np.linalg.norm(b, axis=-1); u = b / beta[..., None]
        v = np.einsum("...o,...oi->...i", u, W)                  # u^T W
        c = -beta * (a * v).sum(-1) / (v * v).sum(-1)
        res = np.linalg.norm(beta[..., None] * a + c[..., None] * v, axis=-1) / np.linalg.norm(beta[..., None] * a, axis=-1)
        return {"axis": "out", "u": u, "c": c, "res": res}
    if A.ndim == 2 and A.shape == (W.shape[0], 1) and B.shape == (W.shape[1], 1):   # token_embd: dW = A B^T, hidden direction in B
        a = A[:, 0]; b = B[:, 0]; nb = np.linalg.norm(b); u = b / nb
        wu = W @ u; c = -nb * (a @ wu) / (wu @ wu)
        res = np.linalg.norm(nb * a + c * wu) / np.linalg.norm(nb * a)
        return {"axis": "in", "u": u, "c": np.asarray(c), "res": np.asarray(res)}
    raise SystemExit(f"unexpected adapter shapes A{A.shape} B{B.shape} for W{W.shape}")

def project(W, f, mult):
    if f["axis"] == "out":
        u = f["u"]; k = (mult * f["c"])[..., None, None]
        return W - k * (u[..., :, None] * np.einsum("...o,...oi->...i", u, W)[..., None, :])
    u = f["u"]; return W - mult * float(f["c"]) * np.outer(W @ u, u)

def extra_project(W, f, r, s):
    """Remove s x the component along r (orthogonalized against the site's AtomicChat u) from what the tensor writes."""
    if f["axis"] == "out":
        u = f["u"]; v = r - (u @ r)[..., None] * u; v = v / np.linalg.norm(v, axis=-1, keepdims=True)
        return W - s * (v[..., :, None] * np.einsum("...o,...oi->...i", v, W)[..., None, :])
    u = f["u"]; v = r - (u @ r) * u; v = v / np.linalg.norm(v); return W - s * np.outer(W @ v, v)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["fit", "apply"]); ap.add_argument("--lora", required=True); ap.add_argument("--src", required=True)
    ap.add_argument("--dst"); ap.add_argument("--mult", type=float, default=1.0); ap.add_argument("--audit"); ap.add_argument("--max-res", type=float, default=0.05)
    ap.add_argument("--extra", action="append", default=[], help="r.f32:mult, extra hidden-space direction removed at every site")
    a = ap.parse_args()
    L = {t.name: t for t in GGUFReader(a.lora).tensors}; sites = sorted({n.rsplit(".lora_", 1)[0] for n in L})
    S = {t.name: t for t in GGUFReader(a.src).tensors}
    miss = [n for n in sites if n not in S]; sites = [n for n in sites if n in S]
    if miss: print(f"[fit] adapter sites not in source (skipped): {miss}", flush=True)
    fits, audit = {}, []
    for n in sites:
        f = fit(w_f32(S[n]), L[n + ".lora_a"].data, L[n + ".lora_b"].data); fits[n] = f
        audit.append({"tensor": n, "axis": f["axis"], "c_mean": float(np.mean(f["c"])), "c_min": float(np.min(f["c"])), "c_max": float(np.max(f["c"])), "res_max": float(np.max(f["res"]))})
        print(f"[fit] {n:38s} {f['axis']:3s} c={np.mean(f['c']):.4f} [{np.min(f['c']):.4f},{np.max(f['c']):.4f}] res_max={np.max(f['res']):.3e}", flush=True)
    worst = max(x["res_max"] for x in audit); cs = np.concatenate([np.ravel(f["c"]) for f in fits.values()])
    print(f"[fit] sites={len(sites)} c: mean={cs.mean():.4f} median={np.median(cs):.4f} min={cs.min():.4f} max={cs.max():.4f} worst_res={worst:.3e}", flush=True)
    if worst > a.max_res: raise SystemExit(f"adapter does not match the projection form on these weights (worst residual {worst:.3e} > {a.max_res})")
    if a.mode == "fit":
        if a.audit: json.dump({"fit": audit}, open(a.audit, "w"), indent=1)
        return
    t0 = time.time(); shutil.copyfile(a.src, a.dst); print(f"[apply] copied in {time.time() - t0:.0f}s", flush=True)
    D = {t.name: t for t in GGUFReader(a.dst, "r+").tensors}; out = []
    for n, f in fits.items():
        t = D[n]; W = w_f32(t); W2 = project(W, f, a.mult)
        for e in a.extra:
            rp, rm = e.rsplit(":", 1); W2 = extra_project(W2, f, np.fromfile(rp, np.float32), float(rm))
        np.asarray(t.data).view(np.uint16)[...] = f32_to_bf16(W2)
        rel = float(np.linalg.norm(W2 - W) / np.linalg.norm(W)); out.append({"tensor": n, "rel_change": rel})
    D = None
    if a.audit: json.dump({"mult": a.mult, "fit": audit, "apply": out}, open(a.audit, "w"), indent=1)
    print(f"[apply] DONE {len(out)} tensors mult={a.mult} extra={a.extra} mean_rel_change={np.mean([x['rel_change'] for x in out]):.5f} in {time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__": main()
