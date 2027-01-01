# Linux / ROCm & High-VRAM Workstation Setup

> [Windows v5.1 launcher and inference checks](DEPLOY-V51.md)

> **v5.1 GGUF** — Use llama.cpp with external PLE. Stock Strata failed DFlash2 warm-up on the tested Windows CUDA configuration. See the [v5.1 compatibility note and optional patch](STRATA-V51.md). The historical examples and throughput numbers below refer to earlier releases.

Each earlier GGUF in this guide is a standalone `--no-ple --no-nextn` file compatible with both **`llama.cpp`** and **Strata Linux** on high-VRAM GPUs (24–48 GB+, tested on AMD Radeon PRO W7900D 48 GiB, ROCm 7.2.4).

## Option 1: `llama.cpp` (`llama-server`)

Use the [main GGUF by filename](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF#active-files), [PLE-Q8_0](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true), and the optional [MTP Q8_0 draft file](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF/blob/3491e7c/mtp-Qwen4-35B-A3B-Q8_0.gguf). The configured context cap in the example is not the measured occupied context.

Requires a `llama.cpp` build with native `qwen4exp`, `--ple`, and `-lzm on` support (the speed table records `d3178706`).

```bash
# Full GPU offload + Q8 PLE + MTP n=3 + f16 KV (fastest on 48 GB GPUs: 137.4 tok/s short / 101.3 tok/s @ 55K)
llama-server \
  -m /path/to/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf \
  --ple /path/to/Qwen4-35B-A3B-PLE-Q8_0.gguf \
  -lzm on -ngl 999 -fa on \
  -ctk f16 -ctv f16 -c 131072 -np 1 -t 8 --jinja \
  --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0 \
  -md /path/to/mtp-Qwen4-35B-A3B-Q8_0.gguf -ctkd f16 -ctvd f16 \
  --host 127.0.0.1 --port 8081
```
*(Swap in `v4-Standard-Mixed-Q4_K_L.gguf` or `Qwen4-35B-A3B-v4-Standard-Mixed-Q6_K.gguf` as needed; on 48 GB cards `f16` KV is 13% faster than `q8_0` at 55K context.)*

- Swap `Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_L.gguf` for `Qwen4-35B-A3B-v4-Standard-Mixed-Q6_K.gguf` on 32–48 GB GPUs for lower KL (v4-Standard Q6_K: `0.00623` weighted KL against merged v4-Standard BF16; see [V4.md](V4.md)). Verify actual VRAM at your context length.
- Omit the `--spec-type draft-mtp ...` flags if running without MTP (`~65–72 tok/s` bare on W7900D; `~85–127 tok/s` with MTP).

## Option 2: Native Strata Linux (`0.2.29` / ROCm `0.1.76` or CUDA)

Convert the GGUF once into a zero-requantize Strata native pack (takes ~40 seconds):

```bash
# 1. Split merged llama.cpp tensors into Strata 40-layer trunk layout (byte-exact slices)
python tools/qwen4_split_gguf.py \
  --gguf /path/to/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_L.gguf \
  --out  /path/to/strata-q4/trunk40.gguf

# 2. Build native dense index (experts stay in trunk40.gguf, zero duplication)
python tools/iq_pack.py \
  --gguf /path/to/strata-q4/trunk40.gguf \
  --out  /path/to/strata-q4/pack --compat-bf16

# 3. Pack MTP sidecar and/or DFlash2 drafter
python tools/qwen4_mtp_rt.py \
  --gguf /path/to/mtp-Qwen4-35B-A3B-Q8_0.gguf \
  --out  /path/to/mtp-rt-iq4nl --experts iq4_nl

python tools/dflash2_pack.py \
  /path/to/Qwen4-35B-A3B-Dflash2/model.safetensors \
  /path/to/Qwen4-35B-A3B-Dflash2/config.json \
  /path/to/qwen4-dflash2.q4_0-selq4.pack --q4_0 --q4_0-selector
```

On W7900D 48 GiB with `--ple-io ram --kv int8 --expert-cache auto --expert-cache-per-layer`:
- **DFlash2 (`--draft dflash2 --draft-tap block-input --draft-fallback none --spec 6`)**: `Q4-Mixed` reaches **105–163.8 tok/s** (8K & 64K, `24.5–25.3 GiB` VRAM); `Q6-Mixed` reaches **109–156.8 tok/s** (`30.1 GiB` VRAM).
- **MTP (`--spec 4 --spec-min-p 0.5`)**: `Q4-Mixed` reaches **104.5–156.6 tok/s**; `Q6-Mixed` reaches **106.8–151.3 tok/s**.
