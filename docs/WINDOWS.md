# Windows / NVIDIA Consumer GPU Guide (RTX 4060 8GB & 12–24GB Cards)

Both **`llama.cpp` (`llama-server.exe`)** and **native Windows Strata (`strata.exe` 0.2.29 / engine 0.1.77)** run the exact same released GGUF files on Windows without requantizing experts.

## Hardware Tier Sizing

| GPU VRAM | Recommended Tier | Recommended PLE | Notes |
| :--- | :--- | :--- | :--- |
| **8 GB VRAM + 24–32 GB RAM** | `IQ3-Mixed` (15.17 GiB) or `Q4-Mixed` (20.08 GiB) | `PLE-Q4.gguf` (11.52 GB) | `IQ3-Mixed` fits 100% in VRAM+RAM; `Q4-Mixed` runs 8K–64K smoothly (`18–44.7 tok/s`) with `--ple-io direct` |
| **12–16 GB VRAM** | **`Q4-Mixed` (20.08 GiB)** *(Sweet Spot)* | `PLE-Q4.gguf` | High VRAM hot-expert hit rate (75–90%+); `IQ3-Mixed` fits almost entirely in 16 GB VRAM |
| **24 GB VRAM** (RTX 3090/4090) | **`Q4-Mixed` (20.08 GiB)** | `PLE-Q4` or `PLE-Q8_0` | 100% of `Q4-Mixed` resident in VRAM |
| **32–48 GB VRAM** (RTX 5090 / W7900D) | **`Q6-Mixed` (26.15 GiB)** | `PLE-Q8_0.gguf` | Near-BF16 lossless (`0.0028–0.0050` KL), 256K context in VRAM |

Verify any downloaded GGUF against [SHA256SUMS](../SHA256SUMS):
```powershell
Get-FileHash -Algorithm SHA256 D:\Models\Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf
```

---

## Option A: Native Windows Strata (`strata.exe` + DFlash2 / MTP + `--ple-io direct`)

Tested on **RTX 4060 Laptop GPU (8 GiB) + 32 GiB RAM + NVMe** with `Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf` + `Qwen4-35B-A3B-PLE-Q4.gguf`:

```powershell
$py    = "$env:LOCALAPPDATA\Strata\terminal\0.1.78\python\python.exe"
$tools = "$env:LOCALAPPDATA\Strata\terminal\0.1.78\tools"

# 1. One-time zero-requantize pack (~42s)
& $py "$tools\qwen4_split_gguf.py" --gguf D:\Models\Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf --out D:\Models\q4-mixed-strata\trunk40.gguf
& $py "$tools\iq_pack.py" --gguf D:\Models\q4-mixed-strata\trunk40.gguf --out D:\Models\q4-mixed-strata\pack --compat-bf16

# 2. Pack MTP sidecar (optional if using DFlash2, needed for draft_vocab.bin / MTP mode)
& $py "$tools\qwen4_mtp_rt.py" --gguf D:\qwen4-q4\mtp-Qwen4-35B-A3B-Q8_0.gguf --out D:\Models\q4-mixed-strata\mtp-rt-iq4nl --experts iq4_nl
```

Key flags for 8 GB VRAM + 32 GB RAM:
- `--ple-io direct`: reads PLE directly from NVMe (`~110k rows/s`, `<14 MiB` per request), freeing **10.7 GiB of RAM** for page-locked routed experts (`--resident-experts`).
- `--kv int8 --max-context 32768` (or `65536`): stays at **~7.1–7.2 GiB VRAM** with ~830–930 MiB headroom.
- **DFlash2 (`--draft dflash2 --draft-tap block-input --draft-fallback none --spec 6`)**: best for coding (**30.3 tok/s**) and thinking (**29.0 tok/s**, +35.5% over MTP).
- **MTP (`--spec 4 --spec-min-p 0.5`)**: best for short Chinese chat (**18.0 tok/s**) and parallel JSON tool calls (**24.8 tok/s**; up to **44.7 tok/s** warm 64K code).

---

## Option B: Windows `llama.cpp` (`llama-server.exe`)

Tested on **RTX 4060 Laptop GPU (8 GiB) + 32 GiB RAM** with `llama.cpp b12973`:

```powershell
llama-server.exe `
  -m D:\Models\Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf `
  --ple D:\Models\Qwen4-35B-A3B-PLE-Q4.gguf -lzm on `
  --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-p-min 0 `
  -md D:\qwen4-q4\mtp-Qwen4-35B-A3B-Q4_K_M.gguf -ctkd q8_0 -ctvd q8_0 `
  -ngl 999 --n-cpu-moe 39 --flash-attn on -fit off `
  -ctk q8_0 -ctv q8_0 -c 65536 -b 2048 -ub 512 -t 8 -tb 8 -np 1 --jinja
```

- Loads in **6.0 s**, uses **6.65–6.71 GiB VRAM** (zero shared-memory spill on 8 GB cards even with desktop active).
- Measured sustained code decode: **32.58 tok/s** (`18.0–24.8 tok/s` on short turns/thinking).
- On 12–16 GB cards, reduce `--n-cpu-moe` (e.g., `24–30` on 12 GB, `14–20` on 16 GB) for much higher throughput; on 24 GB+ cards omit `--n-cpu-moe`.
