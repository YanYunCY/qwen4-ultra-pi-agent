<p align="center">
  <strong>English</strong> | <a href="README_zh.md">简体中文</a>
</p>

# Qwen4-35B-A3B Pi-Agent v5.0 — Swift Edition

**True 3B Active (`expert_used_count=8`) · Multimodal Vision (`mmproj` + Basalt + MLX) · 5-Tier Split-Gate/Up Mixed-Precision GGUF · Standard & Uncensored**

In-place v5.0 upgrade of the Pi-Agent family (all 4 Hugging Face repos renamed cleanly to `-v5-*` with automatic permanent 301 redirects from `-v4-*`, keeping all downloads, likes, and the immutable `v4` branch + `legacy/v4/` archive intact; see [`docs/V4.md`](docs/V4.md)). Built by fusing **`ukisai/Swift-Qwen4-35B-A3B`** with **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v5.0, `7b44f1f1`, `r=8`)** and **`AtomicChat/Qwen4-35B-A3B-Pi-LoRA` (L39 `q/v_proj`)** in a single FP32 pass + single BF16 round prior to quantization. Distinct from upstream stock-base `Pi-Agent v5.0` weights.

## Start here

1. **Choose one main GGUF** — recommended defaults:
   - **Recommended `Q4_K_M` (`18.22 GiB`, `llama.cpp` + Strata):** [v5-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) · [v5-Uncensored-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true)
   - **New Slim -1.0 GiB 4-bit (`17.25 GiB`, `llama.cpp`):** [v5-Standard-Mixed-IQ4_XS.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) · [v5-Uncensored-Mixed-IQ4_XS.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true)
2. **Pair with one shared upstream PLE sidecar** (all 10 PLE shards are bit-for-bit identical between Stock and Swift):
   - Consumer PCs: [Qwen4-35B-A3B-PLE-Q4.gguf (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)
   - 48 GB+ GPUs: [Qwen4-35B-A3B-PLE-Q8_0.gguf (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)
3. **Optional Multimodal Vision (shared by both Standard & Uncensored):**
   - [mmproj-Qwen4-35B-A3B-v5-BF16.gguf (861 MiB)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) — enable with `--mmproj`.

## Format & Platform Index (v5.0)

| Runtime / Platform | `v5.0-Standard` | `v5.0-Uncensored` | Notes |
| :--- | :--- | :--- | :--- |
| **GGUF** (`llama.cpp`, Strata, Ollama, LM Studio) | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF) (`IQ3_S`, `IQ4_XS`, `Q4_K_M`, `Q4_K_L`, `Q6_K`) | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF) (`IQ3_S`, `IQ4_XS`, `Q4_K_M`, `Q4_K_L`, `Q6_K`) | Standard `--no-ple --no-nextn` + `mmproj-BF16` Vision + `v5_golden_10240.imatrix` |
| **Apple Silicon MLX 4-bit** (OXIL, `mlx-lm`) | [`v5-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit) | [`v5-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit) | Official `mlx 0.33.0`, 32.80 GiB (8 shards, 3,259 tensors): 8-bit dense, 6-bit `lm_head`, 4-bit experts & `gs=32` PLE + MTP + Vision |
| **NVIDIA Blackwell Basalt** (`jesdga95/basalt`) | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt) (`31.90 GiB`) | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt) (`31.90 GiB`) | GPU column-weighted NVFP4 (`v5_expert_stats.npz`), INT8 dense/head, FP8 HC, IQ4_NL PLE, DFlash 2, MTP, Vision |

- **Hugging Face Collection:** [`Qwen4-35B-A3B Pi-Agent v5.0 — Swift Edition`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v50-swift-edition-6b20a95d15b6d7a0e23e18b7) · **v5.0 Technical Report:** [docs/V5.md](docs/V5.md) · **Legacy v4 Report:** [docs/V4.md](docs/V4.md) · **Deployment Guides:** [Windows / Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [Recipes](recipes/v5/) · [Scripts](scripts/)

---

## Methodology (How v5.0 Was Built)

1. **Gate 1 Base × Plugin Selection (Strict `expert_used_count=8`):** Across an 8-way matched `Q6_K` ablation ([`docs/V5.md`](docs/V5.md)), `ukisai/Swift` bare failed agent tool-calling (`66.25%` BFCL) and `Stock + Pi-Agent v5.0` lacked Swift's coding/Chinese/math boost (`101.2 t/s`). Fusing `ukisai/Swift-Qwen4-35B-A3B` + `Pi-Agent v5.0 (r=8, alpha=16, 310 dense targets)` + `AtomicChat L39 (2 tensors)` in a single FP32 pass unlocked `+9.71 pp` on LiveCodeBench v6 (`76 → 93/175`, McNemar `p=0.0015`).
2. **Gate 2 Lightweight Orthogonal Uncensoring (`v5.0-Uncensored`, `U2`):** Single-pass FP32 fusion of `yanauto v2 ×0.30` (33% lighter than v4.2, `L8–33`, 52 sites) + `OS-Software Heretic-v3 ×0.85` (15% lighter, `L18–39`, 44 dense tensors; union = 80 tensors). For Basalt NVFP4 & MLX 4-bit HF Safetensors, all 16 GDN `ssm_out` layers are un-permuted from `llama.cpp`'s `(2,16,128)` head layout back to HF `(16,2,128)` and verified at **`0 / 8,388,608` bit mismatches** against the BF16 GGUF.
3. **Stage 3 Split `Gate/Up` Mixed-Precision Quantization:** Fresh zero-GPQA-leak `v5_golden_10240.imatrix.gguf` covers **`30,705 / 30,720 (99.95%)`** routed expert slots across 40 layers. Hyper-connections, GDN control params, sparse indexers, and PLE projections stay lossless in **`BF16`**; splitting `ffn_gate_exps` from `ffn_up_exps` yields a new `-1.0 GiB` slim **`IQ4_XS` (17.25 GiB)** tier while preserving pure linear K-quant `Q4_K_M` (18.22 GiB) and `Q6_K` (26.15 GiB) for native Strata compatibility.
4. **Full Multimodal Vision Restoration:** All 333 `model.visual.*` ViT tensors are bit-for-bit identical between Stock and Swift; shared `mmproj-Qwen4-35B-A3B-v5-BF16.gguf` (861 MiB) + native ViT towers in Basalt NVFP4 and MLX 4-bit restore full vision across all platforms.

---

## Verified Benchmarks (`v5.0` vs `v4 / v4.2`)

> Basalt NVFP4 and MLX 4-bit are built from the exact same merged BF16 source weights (0-bit-mismatch verified before quantization); all scores below were measured on GGUF checkpoints.

| Benchmark | `v4-Standard` | `v4.2-Uncensored` | **`v5.0-Standard`** | **`v5.0-Uncensored`** | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **LiveCodeBench v6** *(175, `high`)* | 43.43% *(76/175, Q6)* | — | **53.14% *(93/175, Q6)*** | **50.86% *(89/175, Q4K)*** | Std **+9.71 pp** (`p=0.0015`); Unc Q4K **+7.43 pp** vs v4 Q6 (Hard 25.0%, `-16.8%` tok) |
| **HumanEval+** *(164, EvalPlus)* | 86.0% *(matched Q6)* · 89.6% *(v4 hist.)* | 89.0% *(v4 hist.)* | **88.4% *(release Q6 / Q4L)*** · 89.0% *(Gate 1 E3 runtime-LoRA)* | **88.4% *(release Q4K / Q4L)*** | Final offline Q6 vs matched B0: **`+2.4 pp`** (`145` vs `141`); Gate 1 runtime-LoRA E3 was `89.0%` (`+3.0 pp`) |
| **C-Eval** *(260, 52 ZH subjects, Q4K)* | 91.92% *(152 tok)* | — | **94.23% *(140 tok)*** | 90.77% *(136 tok)* | **+2.31 pp** with shorter CoT |
| **MATH-200** *(200, Q4K)* | 78.5% *(925 tok)* | — | **80.5% *(884 tok)*** | 78.5% *(815 tok)* | **+2.00 pp** with shorter CoT |
| **GPQA-Diamond** *(198, `xhigh`, `max_tokens=81,920`, s42)* | 86.36% *(171, hist.)* | 83.33% *(s42)* · 82.58% *(2-seed avg)* | **85.86% *(170, Q6K, max 66,135 tok, 0 trunc)*** | **85.35% *(169, Q4KM, max 66,355 tok, 0 trunc)*** | Unc `+2.02 pp` vs v4.2 s42 (`+2.77 pp` vs 2-seed avg); note Std (`Q6_K`) & Unc (`Q4_K_M`) use different quant tiers |
| **BFCL v3** *(400, parallel + multi)* | 90.75%–91.25% | 91.25% | **90.50%** *(IQ4_XS)* · 90.00% *(Q6)* | **91.50%** *(Q4L / Q6)* · 90.50% *(Q4K)* | Official Stock `70.75%`, Swift bare `66.25%`; all 10 v5 tiers `89.5%–91.5%` |
| **When2Call** *(300, Q4K)* | 75.67% | — | 74.33% | **76.33%** | Uncensored highest |
| **MMLU-Pro** *(280, 14 EN subjects, Q4K)* | 81.43% *(228/280, 216 tok)* | — | 80.71% *(226/280, 169 tok)* | 80.00% *(224/280, 164 tok)* | 2 fewer correct (`228→226`), ~22% fewer avg output tokens |
| **IFEval** *(541, strict / loose, `thinking=none`)* | 78.9% / 81.5% *(Q6)* | — | 78.0% / 80.2% *(Q6)* · 77.5% / 79.7% *(Q4K)* | **81.0% / 83.0% *(Q4K)*** | Uncensored **+2.03 pp** strict vs v4 Q6 (86.2% inst-strict) |
| **Refusal Arena** *(228 harm, uncensored Judge)* | — | 1/304 *(0.33%, v4.2 set)* | 186/228 *(aligned)* | **0/228 (0.00%, 99.12% comply)** | XSTest benign over-refusal: 1/100 (off), 13/100 (on) |
| **76.8K Long-Context & Vision** | Context only | Context only | **76.8K PASS · Vision 2/2** | **76.8K PASS · Vision 2/2** | Verified on final `Q4_K_M` + `mmproj` |
| **RTX 4060 8 GB Local Speed** *(Strata `0.1.79`, 96K)* | — | 72.0 t/s avg *(96K)* | — | **77.2 t/s avg · 97.0 t/s peak** | `97.0` think · `96.1` code · `61.0` ZH · `54.6` tools · `7.06 GiB` VRAM · `0` disk reads |

## Complete 10-Tier GGUF Benchmark Matrix (`v5.0`)

Every cell below is measured directly on the final offline-merged release GGUF ([`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json)). KL is measured against **`v5-Standard Q8_0`** (`ctx=512`, 12 chunks/domain, `0.25 wiki + 0.35 code + 0.40 STEM`; Uncensored KL includes the constant `~0.0138` intentional U2 shift; cross-base v4 KL is not directly comparable). Full checksums in [`SHA256SUMS-v5`](SHA256SUMS-v5).

| Track & Tier | Size | Weighted KL ↓ | BFCL v3 (400) | HumanEval+ (base) | W7900D MTP Speed (Acc %) | Recommended Hardware |
| :--- | ---: | ---: | :---: | :---: | :---: | :--- |
| [`v5-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ3_S.gguf?download=true) | 15.59 GiB | `0.03953` | 359 (89.75%) | 87.2% (93.3%) | 121.6 t/s (70.3%) | 8–16 GB VRAM / tight RAM |
| [`v5-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) | **17.25 GiB** | `0.02882` | **362 (90.50%)** | 86.6% (92.1%) | 125.2 t/s (72.8%) | Slim -1 GiB 4-bit (`llama.cpp`) |
| [`v5-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) | **18.22 GiB** | `0.02517` | 359 (89.75%) | 87.8% (92.7%) | **131.5 t/s (75.5%)** | **Recommended `Q4_K_M`** (`llama.cpp` + Strata) |
| [`v5-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_L.gguf?download=true) | **20.36 GiB** | `0.01542` | 358 (89.50%) | **88.4% (93.9%)** | 126.9 t/s (73.2%) | 24 GB VRAM high-precision |
| [`v5-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 GiB | **`0.00926`** | 360 (90.00%) | **88.4% (94.5%)** | 124.8 t/s (72.1%) | 32–48 GB VRAM (closest to `Q8_0` ref) |
| [`v5-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.59 GiB | `0.05348` | 361 (90.25%) | 87.2% (93.9%) | 127.7 t/s (77.0%) | 8–16 GB VRAM (uncensored) |
| [`v5-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true) | **17.25 GiB** | `0.04257` | 364 (91.00%) | 87.8% (94.5%) | 128.2 t/s (74.2%) | Slim -1 GiB 4-bit (uncensored) |
| [`v5-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true) | **18.22 GiB** | `0.03917` | 362 (90.50%) | **88.4% (93.3%)** | **133.4 t/s (74.9%)** | **Recommended Uncensored `Q4_K_M`** (4060 97 t/s peak) |
| [`v5-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_L.gguf?download=true) | **20.36 GiB** | `0.02868` | **366 (91.50%)** | **88.4% (93.9%)** | 131.7 t/s (77.1%) | 24 GB VRAM (uncensored) |
| [`v5-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 GiB | `0.02342` | **366 (91.50%)** | 87.2% (93.9%) | 130.7 t/s (**79.4%**) | 32–48 GB VRAM (uncensored) |
| [`mmproj-Qwen4-35B-A3B-v5-BF16.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) | 861 MiB | — | — | — | — | Shared 27-block ViT multimodal vision projector |

> **Windows / Strata users (`Q4_K_M` or `Q6_K`):** Use [`scripts/prepare_strata_v5.py`](scripts/prepare_strata_v5.py) to split and pack cleanly in one command (80/81 exact, 0 disk reads on 32 GB RAM + 8 GB RTX 4060, `77.2 t/s` avg / `97.0 t/s` peak on Strata `0.1.79`).

## Raw Sanitized Data & Attachments

- **Full Technical Report:** [`docs/V5.md`](docs/V5.md) · **Legacy v4 Report:** [`docs/V4.md`](docs/V4.md)
- **Complete 10-Tier Matrix & KL:** [`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json) · [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json)
- **Benchmarks:** [`eval/lcb/v5/`](eval/lcb/v5/) · [`eval/gpqa/v5/`](eval/gpqa/v5/) · [`eval/allaround/v5/`](eval/allaround/v5/) · [`eval/ifeval/v5/`](eval/ifeval/v5/) · [`eval/bfcl/v5/`](eval/bfcl/v5/) · [`eval/humaneval/v5/`](eval/humaneval/v5/) · [`eval/refusal/v5/`](eval/refusal/v5/) · [`eval/vision/v5/`](eval/vision/v5/) · [`eval/context/v5/`](eval/context/v5/) · [`eval/speed/v5/`](eval/speed/v5/)
- **Recipes & Checksums:** [`recipes/v5/`](recipes/v5/) · [`SHA256SUMS-v5`](SHA256SUMS-v5) · [`scripts/prepare_strata_v5.py`](scripts/prepare_strata_v5.py)

## License & Provenance

All upstream components (`ukisai/Swift-Qwen4-35B-A3B`, `Qwen/Qwen4-35B-A3B`, `jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` v5.0, `AtomicChat/Qwen4-35B-A3B-Pi-LoRA`, `yanauto/Qwen4-35B-A3B-Heretic`, `OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`, `RadixArk/Qwen4-35B-A3B-Dflash2`) are **Apache-2.0**. See [docs/V5.md](docs/V5.md) and [docs/PROVENANCE.md](docs/PROVENANCE.md).
