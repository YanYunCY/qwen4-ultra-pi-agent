#!/usr/bin/env python3
"""Prepare a Strata trunk40.gguf + pack/ directory from a v5 Qwen4-35B-A3B Mixed-Q4_K_M GGUF.

Splits llama.cpp's fused tensors (attn_qkv_gate, ssm_beta_alpha, hc_*_down_inject)
byte-exactly into Strata's 1021-tensor trunk view and squeezes trailing unit
dimensions (n_dims=4 -> canonical 1D/2D/3D) before invoking Strata's iq_pack.py.

Usage:
  python prepare_strata_v5.py \
      --strata-tools /path/to/Strata/terminal/current/tools \
      --gguf Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf \
      --out-dir ./v5-q4k-unc-strata
"""
from __future__ import annotations
import argparse
import subprocess
import sys
from pathlib import Path
import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strata-tools", required=True, help="Path to Strata terminal/tools directory")
    ap.add_argument("--gguf", required=True, help="Input v5 Mixed-Q4_K_M GGUF file")
    ap.add_argument("--out-dir", required=True, help="Output directory (creates trunk40.gguf and pack/)")
    a = ap.parse_args()

    tools_dir = Path(a.strata_tools).resolve()
    sys.path.insert(0, str(tools_dir))
    from _paths import gguf_lib
    import qwen4_split_gguf as qs

    gguf = gguf_lib()
    out_dir = Path(a.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    trunk = out_dir / "trunk40.gguf"
    pack = out_dir / "pack"

    r = gguf.GGUFReader(str(Path(a.gguf).resolve()))
    meta = {k: f.contents() for k, f in r.fields.items() if not k.startswith("GGUF.")}
    p = "qwen4exp."
    block_count = int(meta[p + "block_count"])
    n_mtp = int(meta.get(p + "nextn_predict_layers", 0) or 0)
    trunk_layers = block_count - n_mtp
    splits = qs.merged_splits(meta)
    drop_prefix = f"blk.{trunk_layers}."

    w = gguf.GGUFWriter(str(trunk), arch="qwen4exp")
    w.data_alignment = r.alignment
    for key, f in r.fields.items():
        if key.startswith("GGUF.") or key == "general.architecture" or key.startswith("split."):
            continue
        vtype = gguf.GGUFValueType(f.types[0])
        subtype = gguf.GGUFValueType(f.types[1]) if len(f.types) > 1 else None
        val = f.contents()
        if key == p + "block_count":
            val = trunk_layers
        elif key == p + "nextn_predict_layers":
            continue
        elif key in (p + "attention.compress_ratios", p + "attention.recurrent_layers"):
            val = list(val)[:trunk_layers]
        w.add_key_value(key, val, vtype, subtype)

    written = 0
    for t in r.tensors:
        if t.name.startswith(drop_prefix) or t.name == "per_layer_token_embd.weight":
            continue
        data = t.data
        while data.ndim > 1 and data.shape[0] == 1:
            data = data[0]
        if t.name in splits:
            rows = int(t.shape[1]) if len(t.shape) > 1 else 1
            row_bytes = data.nbytes // rows
            flat = data.reshape(-1).view(np.uint8)
            for name, r0, r1 in splits[t.name]:
                part = np.ascontiguousarray(flat[r0 * row_bytes : r1 * row_bytes]).reshape(r1 - r0, row_bytes)
                w.add_tensor(name, part, raw_dtype=t.tensor_type)
                written += 1
        else:
            w.add_tensor(t.name, data, raw_dtype=t.tensor_type)
            written += 1

    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    print(f"Wrote {trunk} ({written} tensors)")

    cmd = [sys.executable, str(tools_dir / "iq_pack.py"), "--gguf", str(trunk), "--out", str(pack), "--compat-bf16"]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
