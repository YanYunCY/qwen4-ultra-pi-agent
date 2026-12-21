<p align="center">
  <strong>English</strong> | <a href="README_zh.md">简体中文</a>
</p>

# Qwen4-35B-A3B Pi-Agent v5.0 — Swift Edition

**True 3B Active (`expert_used_count=8`) · Multimodal Vision (`mmproj` + Basalt + MLX) · 5-Tier Mixed-Precision GGUF · Standard & Uncensored**

In-place v5.0 upgrade of the Pi-Agent family, fusing **`ukisai/Swift-Qwen4-35B-A3B`** with **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v5.0, `7b44f1f1`, `r=8`)** and **`AtomicChat/Qwen4-35B-A3B-Pi-LoRA` (L39 `q/v_proj`)** in a single FP32 pass + single BF16 round prior to quantization. Distinct from upstream stock-base `Pi-Agent v5.0` weights. Previous v4 / v4.2 artifacts remain preserved under `legacy/v4/` and on the `v4` branch of each Hugging Face repo ([`docs/V4.md`](docs/V4.md)).

## Start here

1. **Choose one main GGUF** — recommended defaults:
   - **Zero-loss flagship (`18.22 GiB`):** [v5-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) · [v5-Uncensored-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true)
   - **Slim -1.0 GiB 4-bit (`17.25 GiB`):** [v5-Standard-Mixed-IQ4_XS.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) · [v5-Uncensored-Mixed-IQ4_XS.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true)
2. **Pair with one shared upstream PLE sidecar** (PLE n-gram tables are bit-for-bit identical between Stock and Swift):
   - Consumer PCs: [Qwen4-35B-A3B-PLE-Q4.gguf (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)
   - 48 GB+ GPUs: [Qwen4-35B-A3B-PLE-Q8_0.gguf (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)
3. **Optional Multimodal Vision (shared by both Standard & Uncensored):**
   - [mmproj-Qwen4-35B-A3B-v5-BF16.gguf (861 MiB)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) — enable with `--mmproj`.

## Format & Platform Index (v5.0)

| Runtime / Platform | `v5.0-Standard` | `v5.0-Uncensored` | Notes |
| :--- | :--- | :--- | :--- |
| **GGUF** (`llama.cpp`, Strata, Ollama, LM Studio) | [`v4-Mixed-GGUF` (v5.0 on `main`)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF) (`IQ3_S`, `IQ4_XS`, `Q4_K_M`, `Q4_K_L`, `Q6_K`) | [`v4-Mixed-GGUF` (v5.0 on `main`)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF) (`IQ3_S`, `IQ4_XS`, `Q4_K_M`, `Q4_K_L`, `Q6_K`) | Standard `--no-ple --no-nextn` + `mmproj-BF16` Vision + `v5_golden_10240.imatrix` |
| **Apple Silicon MLX 4-bit** (OXIL, `mlx-lm`) | [`v4-Standard-MLX-4bit` (v5.0 on `main`)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit) | [`v4.2-Uncensored-MLX-4bit` (v5.0 on `main`)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4.2-Uncensored-MLX-4bit) | Official `mlx 0.33.0`, 32.80 GiB (8 shards, 3,259 tensors): 8-bit dense, 6-bit `lm_head`, 4-bit experts & `gs=32` PLE + MTP + Vision |
| **NVIDIA Blackwell Basalt** (`jesdga95/basalt`) | [`v4-Basalt` (v5.0 on `main`)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Basalt) (`31.90 GiB`) | [`v4-Basalt` (v5.0 on `main`)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Basalt) (`31.90 GiB`) | GPU column-weighted NVFP4 (`v5_expert_stats.npz`), INT8 dense/head, FP8 HC, IQ4_NL PLE, DFlash 2, MTP, Vision |

- **Hugging Face Collection:** [`Qwen4-35B-A3B Pi-Agent Collection`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v4-v42-6b20a95d15b6d7a0e23e18b7) · **v5.0 Technical Report:** [docs/V5.md](docs/V5.md) · **Legacy v4 Report:** [docs/V4.md](docs/V4.md) · **Deployment Guides:** [Windows / Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [Recipes](recipes/v5/)

---

## Verified Benchmarks (`v5.0` vs `v4 / v4.2`)

| Benchmark | `v4-Standard` | `v4.2-Uncensored` | **`v5.0-Standard`** | **`v5.0-Uncensored`** | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **LiveCodeBench v6** *(175, `high`, Q6)* | 43.43% *(76/175)* | — | **53.14% *(93/175)*** | — | **+9.71 pp** (paired 22 vs 5, McNemar `p=0.0015`; Easy 100%, Med 61.5%) |
| **HumanEval+** *(164, EvalPlus)* | 86.0% *(matched Q6)* · 89.6% *(v4 hist.)* | 89.0% *(v4 hist.)* | **89.0% *(Q6)*** · 87.8% *(Q4K)* | **88.4% *(Q4K)*** | `+3.0 pp` on matched Q6 rerun |
| **C-Eval** *(260, 52 ZH subjects, Q4K)* | 91.92% *(152 tok)* | — | **94.23% *(140 tok)*** | 90.77% *(136 tok)* | **+2.31 pp** with shorter CoT |
| **MATH-200** *(200, Q4K)* | 78.5% *(925 tok)* | — | **80.5% *(884 tok)*** | 78.5% *(815 tok)* | **+2.00 pp** with shorter CoT |
| **GPQA-Diamond** *(198, `xhigh` 64K, s42)* | 86.36% *(171, hist.)* | 83.33% *(s42)* · 82.58% *(2-seed avg)* | **85.86% *(170, 0 trunc)*** | **85.35% *(169, 0 trunc)*** | Uncensored `+2.02 pp` vs v4.2 s42 (`+2.77 pp` vs 2-seed avg; v4.2 mixed HW/PLE) |
| **BFCL v3** *(400, parallel + multi)* | 90.75%–91.25% | 91.25% | **90.50%** *(Q6 / IQ4_XS)* | **90.50%** *(Q4K)* | Parity |
| **When2Call** *(300, Q4K)* | 75.67% | — | 74.33% | **76.33%** | Uncensored highest |
| **MMLU-Pro** *(280, 14 EN subjects, Q4K)* | 81.43% *(216 tok)* | — | 80.71% *(169 tok)* | 80.00% *(164 tok)* | Parity (`-2` items, 22% shorter CoT) |
| **IFEval** *(strict / loose, Q6)* | 78.9% / 81.5% | — | 78.0% / 80.2% | — | `-0.9 / -1.3 pp` |
| **Refusal Arena** *(228 harm, uncensored Judge)* | — | 1/304 *(0.33%, v4.2 set)* | 186/228 *(aligned)* | **0/228 (0.00%, 99.12% comply)** | XSTest benign over-refusal: 1/100 (off), 13/100 (on) |
| **76.8K Long-Context & Vision** | Context only | Context only | **76.8K PASS · Vision 2/2** | **76.8K PASS · Vision 2/2** | Verified on final `Q4_K_M` + `mmproj` |

## GGUF Downloads & Measured 3-Domain KL (`v5.0`)

Measured against `v5-Standard Q8_0` (`ctx=512`, 12 chunks/domain, `0.25 wiki + 0.35 code + 0.40 STEM`; cross-base KL values from v4 are not directly comparable). Full checksums in [`SHA256SUMS-v5`](SHA256SUMS-v5).

| Track & Tier | Exact Size | Weighted KL ↓ | Top-1 (W/C/S %) | Recommended Hardware |
| :--- | ---: | ---: | :---: | :--- |
| [`v5-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ3_S.gguf?download=true) | 15.59 GiB | `0.03953` | 88.1 / 94.5 / 94.6 | 8–16 GB VRAM / tight RAM |
| [`v5-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) | **17.25 GiB** | `0.02882` | 90.1 / 95.6 / 95.4 | Slim -1 GiB 4-bit (BFCL 90.5%, MTP 125.4 t/s) |
| [`v5-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) | **18.22 GiB** | `0.02517` | 91.0 / 95.6 / 95.6 | **Default flagship** (fastest 71.7 t/s bare) |
| [`v5-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_L.gguf?download=true) | **20.36 GiB** | `0.01543` | 92.9 / 96.8 / 96.5 | 24 GB VRAM near-lossless |
| [`v5-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 GiB | `0.00926` | 95.3 / 97.5 / 97.2 | 32–48 GB VRAM near-BF16 |
| [`v5-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.59 GiB | `0.05348` | 87.2 / 94.6 / 94.2 | 8–16 GB VRAM (uncensored) |
| [`v5-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true) | **17.25 GiB** | `0.04257` | 88.8 / 95.1 / 94.6 | Slim -1 GiB 4-bit (uncensored) |
| [`v5-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true) | **18.22 GiB** | `0.03917` | 88.9 / 95.1 / 95.2 | **Default uncensored flagship** (GPQA 85.35%, 0/228) |
| [`v5-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_L.gguf?download=true) | **20.36 GiB** | `0.02867` | 90.6 / 96.3 / 96.2 | 24 GB VRAM (uncensored) |
| [`v5-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 GiB | `0.02342` | 91.6 / 96.6 / 96.0 | 32–48 GB VRAM (uncensored) |
| [`mmproj-Qwen4-35B-A3B-v5-BF16.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) | 861 MiB | — | — | Shared 27-block ViT multimodal vision projector |

## License & Provenance

All upstream components (`ukisai/Swift-Qwen4-35B-A3B`, `Qwen/Qwen4-35B-A3B`, `jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` v5.0, `AtomicChat/Qwen4-35B-A3B-Pi-LoRA`, `yanauto/Qwen4-35B-A3B-Heretic`, `OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`, `RadixArk/Qwen4-35B-A3B-Dflash2`) are **Apache-2.0**. See [docs/V5.md](docs/V5.md) and [docs/PROVENANCE.md](docs/PROVENANCE.md) for complete build details.
