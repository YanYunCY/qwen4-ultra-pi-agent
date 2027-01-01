# Windows / NVIDIA Consumer GPU Guide (RTX 4060 8GB & 12–24GB Cards)

> [Windows v5.1 launcher and inference checks](DEPLOY-V51.md)

> **v5.1 GGUF** — Use llama.cpp with external PLE. Stock Strata failed DFlash2 warm-up on the tested Windows CUDA configuration. See the [v5.1 compatibility note and optional patch](STRATA-V51.md). The historical examples and throughput numbers below refer to earlier releases.

For the earlier files tested here, both **`llama.cpp` (`llama-server.exe`)** and **native Windows Strata (`strata.exe` 0.2.29 / engine 0.1.77)** run the exact same released GGUF files on Windows without requantizing experts.

---

## 🔥 Critical Discovery: 2.7× Speedup on Intel Hybrid CPUs + 8 GB GPUs (57.7–87.3 tok/s, 0 Expert Disk Reads)

When running `Q4K-Mixed` (17.76 GiB) on an **8 GB RTX 4060 Laptop GPU + 32 GB RAM + Intel hybrid CPU (8 P-cores + 16 E-cores)** under native Windows `strata.exe + DFlash2`, we discovered two high-impact tuning fixes that unlocked a **2.6×–2.8× speedup** and eliminated a Windows pinned-memory crash:

1. **Fix E-Core Barrier Stall (`--pool-affinity p-cores`)**:
   - By default, `strata.exe` spawns `15` CPU expert workers mixing **7 P-cores + 8 slower E-cores** inside the same synchronous per-layer barrier. Every MoE layer stalls waiting for the slowest E-core.
   - Adding **`--pool-affinity p-cores`** restricts the expert pool to **pure P-cores** (no BIOS changes needed), slashing CPU pool drain latency and jumping decode speed from `21–33 tok/s` to **`57.7–87.3 tok/s`** while cutting TTFT from `1.03–1.50 s` down to **`0.38–0.84 s`**! *(Note: standard all-big-core AMD Ryzen / non-hybrid CPUs do not suffer from E-core barrier stalls and can simply use the default `--pool-affinity all` / `-PoolAffinity all`; AMD hybrid Zen 4c/5c APUs may still benefit from `p-cores` or `measure`.)*
2. **Avoid Windows 32 GB RAM Pinned-Memory Ceiling (`$env:STRATA_RESIDENT_HEADROOM_GIB = '5.5'`)**:
   - On Windows 11 with 32 GB RAM, when free RAM rises above ~18 GiB, Strata's default 4 GiB headroom tries to `cudaHostAlloc` >14.3 GiB of page-locked memory (including extra prompt-lend slots), hitting Windows' per-process pinned-memory ceiling (`[pinned-memory-exhausted]`).
   - Setting **`$env:STRATA_RESIDENT_HEADROOM_GIB = '5.5'`** caps page-locked RAM at `~13.2 GiB` — safely under Windows' limit while still holding **100% of all 10,240 experts in VRAM (1,440 slots) + pinned RAM (8,800 experts) with `0 blob reads from the file`**!

### Verified A/B Before vs. After (RTX 4060 Laptop 8 GB + 32 GB RAM, `Q4K-Mixed` + `PLE-Q4`, 8K, DFlash2)

| Case | Default Strata (15 hybrid threads) | **Tuned Strata (`--pool-affinity p-cores` + `HEADROOM=5.5`)** | Speedup |
| :--- | :---: | :---: | :---: |
| 1. Short ZH Chat (MoE) | `21.2 tok/s` (TTFT `1.03 s`) | **`57.7 tok/s`** (TTFT **`0.38 s`**, PP `130.3 tok/s`) | **2.7×** |
| 2. Python Code (`merge_intervals`) | `32.6 tok/s` (TTFT `1.14 s`) | **`87.3 tok/s`** (TTFT **`0.61 s`**, drafts `82/95 = 86.3%`) | **2.7×** |
| 3. Thinking Mode (`high`, Day 28) | `27.8 tok/s` (TTFT `1.22 s`) | **`72.9 tok/s`** (TTFT **`0.67 s`**, drafts `64/90`) | **2.6×** |
| 4. Parallel Tool Call (2 cities) | `20.6 tok/s` (TTFT `1.50 s`) | **`58.7 tok/s`** (TTFT **`0.84 s`**, PP **`289.0 tok/s`**) | **2.8×** |
| Peak VRAM / Peak RAM / Expert Disk Reads | `6.88 GiB` / `28.2 GiB` / `2,550–4,490 blobs` | **`7.09 GiB`** / **`26.9 GiB`** / **`0 expert file reads`** | **0 File Reads** |

### 32 GB RAM Long-Context Single-User Coding Agent Profile (96K Sweet Spot vs. 64K / 128K)

By default, Strata allocates `--prompt-cache 6` (up to 6 full conversation checkpoints) plus a `1.28 GiB` multi-conversation cache (`--conversation-cache-mib`). On a 32 GB Windows laptop running long Coding Agent sessions, those extra checkpoints add ~4–5 GiB of RAM pressure. For single-user daily Coding Agents (`--parallel 1`), tightening cache flags (`--prompt-cache 1 --prompt-cache-every 0 --conversation-cache-mib 0`) frees that RAM so you can keep **`STRATA_RESIDENT_HEADROOM_GIB=5.5`** AND run **`96K` (`98304`)** at nearly full 64K speed:

```powershell
$env:STRATA_RESIDENT_HEADROOM_GIB = '5.5'
# Recommended 96K golden sweet spot alongside --pool-affinity p-cores --kv int8:
# --max-context 98304 --prompt-cache 1 --prompt-cache-every 0 --conversation-cache-mib 0
```

| Context (`--max-context`) | GPU Hot Experts | Pinned Expert RAM | Same-Prompt Code Decode | Peak VRAM | Strata WS / Free System RAM |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **64K (`65536`)** | `880` | `13.68 GiB` | **`78.5 tok/s`** *(74.7–79.1 @ 49K ctx)* | `6,831 MiB` | `14.57 GiB` / `5.2 GiB` |
| **96K (`98304`) ★ Sweet Spot** | **`600`** | **`12.88 GiB`** | **`73.9 tok/s`** *(-5.8% vs 64K)* | **`6,893 MiB`** | **`14.43 GiB` / `5.2 GiB`** |
| **128K (`131072`)** | `360` | `12.89 GiB` | `67.8 tok/s` *(-13.6% vs 64K)* | `7,001 MiB` | `14.58 GiB` / `5.0 GiB` |

- **Sustained Long-Session Prefill (RTX 4060 8 GB):** up to **`1,206–1,833 tok/s`** on 4K–42K tool outputs, cache-hit TTFT **`0.17–0.33 s`**.
- **Recommended Thinking Level:** use **`reasoning_effort="high"`** for daily coding (or `"low"` for quick edits) — `"xhigh"` can overthink on routine tasks and burn 20K–30K tokens in a single turn.

### v4.2-Uncensored RTX 4060 8 GB + 32 GB RAM Measured Sweep (`Q4K` 18.22 GiB vs `IQ3` 15.43 GiB)

Below are decode rates with the stated context caps, not necessarily that many input tokens. The Q4 runs without extra VRAM reserve used headroom 4.5 and started with about 23 GB free RAM; the 68.1 tok/s IQ3 run used headroom 7.0. On the 96K Q4 profiles, adding a VRAM reserve and changing other inputs was associated with 72.0 vs 61.8 tok/s; the sweep was not a one-variable test. Full JSON: [`eval/speed/v4/rtx4060_v42_sweep.json`](../eval/speed/v4/rtx4060_v42_sweep.json).

| Config | Avg tok/s | ZH | Code | Thinking (`high`) | Tool | Pinned Experts | Disk Blobs | Free RAM | Peak VRAM |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`v4.2 Q4K` 64K (`HEADROOM=4.5`, no VR)** | **75.6** | 67.1 | **89.5** | **88.2** | **57.7** | 15.11 GiB | **0** | 4.86 GB | 6,892 MiB |
| **`v4.2 Q4K` 96K (`HEADROOM=4.5`, no VR)** | **72.0** | 62.8 | **82.0** | **86.5** | 56.5 | 15.21 GiB | **0** | 5.28 GB | 6,911 MiB |
| **`v4.2 IQ3` 96K (`HEADROOM=7.0`, no VR)** | 68.1 | 61.9 | 73.2 | 83.7 | 53.7 | 12.53 GiB | **0** | **7.80 GB** | 7,100 MiB |
| `v4.2 Q4K` 96K + `--vram-reserve-mib 832` | 61.8 | 52.5 | 68.5 | 69.9 | 56.3 | 15.21 GiB | 0 | 4.66 GB | 7,053 MiB |

- **On-Demand Auto-Load / Idle-Unload Proxy:** [`scripts/strata-ondemand-proxy.cjs`](../scripts/strata-ondemand-proxy.cjs) provides an Ollama-style OpenAI-compatible local proxy (`0` idle VRAM/RAM; auto-loads Strata on first request and unloads after `LLAMA_IDLE_MIN` idle minutes).

---

## Hardware Tier Sizing

| GPU VRAM | Recommended Tier | Recommended PLE | Notes |
| :--- | :--- | :--- | :--- |
| **8 GB VRAM + 24–32 GB RAM** | **`Q4K-Mixed` (17.76 GiB)** or `IQ3-Mixed` (15.17 GiB) | `PLE-Q4.gguf` (11.52 GB) | `Q4K-Mixed` is pure linear K-quant (`Q5_K/Q4_K/Q3_K`), fits 100% in VRAM+RAM with `0` expert file reads (`57.7–87.3 tok/s` on Strata+DFlash2, `23.3–34.3 tok/s` on `llama-server` 64K+MTP) |
| **12–16 GB VRAM** | **`Q4-Mixed` (20.08 GiB)** or `Q4K-Mixed` (17.76 GiB) | `PLE-Q4.gguf` | High VRAM hot-expert hit rate (75–90%+); `IQ3-Mixed` fits almost entirely in 16 GB VRAM |
| **24 GB VRAM** (RTX 3090/4090) | **`Q4-Mixed` (20.08 GiB)** *(or `Q4K-Mixed` for 256K)* | `PLE-Q4` or `PLE-Q8_0` | 100% of `Q4-Mixed` resident in VRAM; `Q4K-Mixed` runs 256K in `23.0 GiB` |
| **32–48 GB VRAM** (RTX 5090 / W7900D) | **`Q6-Mixed` (26.15 GiB)** | `PLE-Q8_0.gguf` | Near-BF16 lossless (`0.0028–0.0050` KL), 256K context in `31.5 GiB` VRAM |

Verify any downloaded GGUF against [SHA256SUMS-v4](../SHA256SUMS-v4) (or legacy v3 [SHA256SUMS](../SHA256SUMS)):
```powershell
Get-FileHash -Algorithm SHA256 D:\Models\Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf
```

---

## Option A: Native Windows Strata (`strata.exe` + DFlash2 / MTP + `--ple-io direct` + `--pool-affinity p-cores`)

```powershell
$py    = "$env:LOCALAPPDATA\Strata\terminal\0.1.78\python\python.exe"
$tools = "$env:LOCALAPPDATA\Strata\terminal\0.1.78\tools"

# 1. One-time zero-requantize pack (~40s; zero expert duplication)
& $py "$tools\qwen4_split_gguf.py" --gguf D:\Models\Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf --out D:\Models\v42-q4k-unc-strata\trunk40.gguf
& $py "$tools\iq_pack.py" --gguf D:\Models\v42-q4k-unc-strata\trunk40.gguf --out D:\Models\v42-q4k-unc-strata\pack --compat-bf16

# 2. Pack MTP sidecar (provides draft_vocab.bin + optional MTP mode) and DFlash2 pack
& $py "$tools\qwen4_mtp_rt.py" --gguf D:\qwen4-q4\mtp-Qwen4-35B-A3B-Q8_0.gguf --out D:\Models\q4-mixed-strata\mtp-rt-iq4nl --experts iq4_nl
& $py "$tools\dflash2_pack.py" model.safetensors config.json D:\Models\q4-mixed-strata\qwen4-dflash2.q4_0-selq4.pack --q4_0 --q4_0-selector
```

Set the Windows 32 GB RAM headroom guard and launch with `--pool-affinity p-cores`:
```powershell
$env:STRATA_RESIDENT_HEADROOM_GIB = '5.5'
# Key engine args inside your Strata profile JSON:
# --pack D:\Models\q4k-mixed-strata\pack --native D:\Models\q4k-mixed-strata\trunk40.gguf
# --ple-gguf D:\Models\Qwen4-35B-A3B-PLE-Q4.gguf --ple-io direct
# --expert-profile <Strata>\data\qwen4_strp_ranks.bin --expert-cache auto --expert-cache-per-layer
# --resident-experts --pool-affinity p-cores --kv int8 --max-context 32768 --prefill auto
# --mtp D:\Models\q4-mixed-strata\mtp-rt-iq4nl
# --draft dflash2 --draft-model D:\Models\q4-mixed-strata\qwen4-dflash2.q4_0-selq4.pack
# --draft-tap block-input --draft-fallback none --spec 6 --spec-min-p 0.5
```

---

## Option B: Windows `llama.cpp` (`llama-server.exe`)

Tested on **RTX 4060 Laptop GPU (8 GiB) + 32 GiB RAM** with `llama.cpp b12973`:

```powershell
llama-server.exe `
  -m D:\Models\Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf `
  --ple D:\Models\Qwen4-35B-A3B-PLE-Q4.gguf -lzm on `
  --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-p-min 0 `
  -md D:\qwen4-q4\mtp-Qwen4-35B-A3B-Q4_K_M.gguf -ctkd q8_0 -ctvd q8_0 `
  -ngl 999 --n-cpu-moe 39 --flash-attn on -fit off `
  -ctk q8_0 -ctv q8_0 -c 65536 -b 2048 -ub 512 -t 8 -tb 8 -np 1 --jinja
```

- Loads in **6.1 s**, uses **6.70 GiB VRAM** (zero shared-memory spill even with desktop active).
- Measured decode on `Q4K-Mixed`: **23.3 tok/s** ZH chat, **29.3–34.3 tok/s** code, **30.7 tok/s** thinking (`high`).
- Always pin `-t 8 -tb 8` to P-core count on hybrid Intel CPUs; on 12–16 GB cards lower `--n-cpu-moe` (e.g., `24–30` on 12 GB, `14–20` on 16 GB); on 24 GB+ cards omit `--n-cpu-moe`.
