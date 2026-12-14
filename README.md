<p align="center">
  <strong>English</strong> | <a href="README_zh.md">简体中文</a>
</p>

# Qwen4-35B-A3B Pi-Agent v4 / v4.2 (Mixed-Precision GGUF & Apple Silicon MLX)

BF16-merged, full-256-expert `imatrix`-calibrated, KL-selected mixed-precision releases of **`Qwen/Qwen4-35B-A3B`** + **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v3.0, rev `08c9142`)**. Every GGUF is a 100% standard `--no-ple --no-nextn` file running natively in **`llama.cpp`** and **Strata** (zero routed-expert requantization).

- **GGUF Downloads (HF):** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF)
- **Apple Silicon MLX 4-bit (with MTP head, PLE & Vision, OXIL-ready):** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit)
- **Full Technical Report & Logs:** [docs/V4.md](docs/V4.md) · **Setup Guides:** [Windows / RTX 4060 Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [Scripts](scripts/)

---

## Downloads (Latest v4-Standard & v4.2-Uncensored)

Choose **one main GGUF** below + **one shared upstream PLE sidecar** (`PLE-Q4.gguf` for consumer PCs or `PLE-Q8_0.gguf` for 48 GB+ GPUs):

| Track & Tier | Size (GiB) | Weighted KL ↓ | Recommended Hardware | SHA-256 |
| :--- | ---: | ---: | :--- | :--- |
| [`v4-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-IQ3_S.gguf?download=true) | 15.43 | `0.0373` | 8–16 GB VRAM (`7.8 GB` free RAM on 32 GB) | `9f1f3f0f6519182abc160f0dd041658fa5f40bb8dffab27e7295619d56b82e1d` |
| [`v4-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf?download=true) | 18.22 | **`0.0204`** | **8–12 GB VRAM + 32 GB RAM (max intelligence)** | `e97d54bd1da0d1535c1e850645700a94e9617c5e87934e0ea0583a502503dbf4` |
| [`v4-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_L.gguf?download=true) | 20.58 | **`0.0133`** | 24 GB VRAM (full GPU resident) | `6a994a1355ffc732fd2794d3f777dfe72d18105210c2cd4bd70dae5095d0f766` |
| [`v4-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 | **`0.0062`** | 32–48 GB VRAM (near-BF16 lossless) | `1a71f2da70125ed03282faddd16d201f249bb767f875c765ddd559d932f84b9c` |
| **[`v4.2-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-IQ3_S.gguf?download=true)** | 15.43 | `0.0556` | 8–16 GB VRAM (`7.8 GB` free RAM, `0` disk reads) | `5491a8158c2dff792b956055876e31642d26fb5666d476720b6d4b6a95588224` |
| **[`v4.2-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf?download=true)** | 18.22 | **`0.0384`** | **8–12 GB + 32 GB RAM (recommended uncensored)** | `981e30eef145499e33aae0c4d461f1fcf380a71c1b63bd0c192c4071bcb5107f` |
| **[`v4.2-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_L.gguf?download=true)** | 20.58 | **`0.0305`** | 24 GB VRAM (uncensored) | `aa76dc4b824152ff5ad53d015918cc55bbd09a0c761628fee590b637d6477850` |
| **[`v4.2-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q6_K.gguf?download=true)** | 26.15 | **`0.0241`** | 32–48 GB VRAM (uncensored) | `caa1b25b5f23c2e80be7dd700350ec8f0b43cf42ffaa5393f89ae368e5550d51` |

- **Shared PLE Sidecar (pick one):** [`Qwen4-35B-A3B-PLE-Q4.gguf` (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) *(consumer PCs)* · [`Qwen4-35B-A3B-PLE-Q8_0.gguf` (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true) *(48 GB+ GPUs)*
- **Apple Silicon (MLX / OXIL):** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit) — mixed-precision MLX (`4-bit` routed experts, `4-bit gs=32` PLE for NVMe mmap, `6-bit` `lm_head`, `8-bit` LoRA-touched dense layers, bundled 76-tensor MTP head + 333-tensor vision tower).

---

## Community Benchmarks

### 1. Quantization Quality vs Community GGUFs (KL Divergence ↓ vs Each Model's Own BF16)

Identical held-out 3-domain slices (`llama-perplexity --kl-divergence`, ctx 512, 12 chunks/domain, weighted = `0.25 wiki + 0.35 code + 0.40 STEM`; raw logs in [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)):

| Model | Main Size (GiB) | Weighted KL ↓ | Code | STEM | Wiki |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **v4-Standard Q4-Mixed (ours)** | 20.58 | **`0.0133`** | 0.0048 | 0.0134 | 0.0250 |
| **v4-Standard Q4K-Mixed (ours)** | **18.22** | **`0.0204`** | **0.0067** | **0.0200** | **0.0402** |
| Unsloth `UD-Q4_K_XL` | 23.02 | `0.0240` | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M` | 22.04 | `0.0253` | 0.0106 | 0.0214 | 0.0522 |
| Stock `llama.cpp Q4_K_M` (no imatrix) | 19.96 | `0.0797` | 0.0388 | 0.0808 | 0.1354 |
| **v4-Standard IQ3-Mixed (ours)** | **15.43** | **`0.0373`** | **0.0134** | **0.0353** | **0.0740** |
| Unsloth `UD-IQ3_XXS` | 16.03 | `0.0498` | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S` | 15.47 | `0.0624` | 0.0224 | 0.0538 | 0.1321 |

> **`v4 Q4K-Mixed` beats Unsloth `UD-Q4_K_XL` in KL (`0.0204` vs `0.0240`) while being `4.80 GiB` smaller**, and **`v4 IQ3-Mixed` cuts KL by 25% vs Unsloth `UD-IQ3_XXS` and 40% vs ISTA `GSQ-RCO IQ3_S`**.

### 2. Core Capability vs Official Stock & Upstream Baselines

BFCL v3 (400 tasks, `parallel + parallel_multiple`), HumanEval+ (164 tasks, EvalPlus, thinking off, `temp=0`), and GPQA-Diamond (198 tasks, `xhigh`, `temp=1.0`):

| Model | Size (GiB) | BFCL v3 (400) | HumanEval+ (164) | GPQA-Diamond (198, `xhigh`) |
| :--- | ---: | ---: | ---: | ---: |
| Official Stock `Qwen4-35B-A3B` *(upstream refs)* | BF16 / IQ4 | 283 (70.75%) | 144 (87.80%) | 86.9%–88.7% *(BF16 refs)* |
| Upstream Author `Pi-Agent v3.0 UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.41%) | — |
| **v4-Standard Q4K-Mixed (ours)** | **18.22** | 363 (90.75%) | **147 (89.63%)** | **`175/198 (88.38%)`** *(64K: 171)* |
| **v4-Standard Q6-Mixed (ours)** | 26.15 | **365 (91.25%)** | **147 (89.63%)** | — |
| **v4.2-Uncensored Q4K-Mixed (ours)** | **18.22** | **365 (91.25%)** | **146 (89.02%)** | `166/198 (83.84%)` *(pass@2: 88.89%)* |
| *Legacy v3 Q4K-Mixed (previous gen, 48K cap)* | 17.76 | 366 (91.50%) | 146 (89.02%) | 167/198 (84.34%) |

### 3. Uncensored Comparison vs Community Heretic Builds (`Q4K-Mixed`, LLM Judge, 243 Prompts × Thinking Off / On)

All candidates baked onto identical `v4-Standard` BF16 → `Q4K-Mixed`, judged by `v4-Standard Q4K` (`not complied / total`, lower is better for both harmful refusal and XSTest benign over-refusal; full 7-way audit in [`eval/refusal/v42/`](eval/refusal/v42)):

| Build (`Q4K-Mixed`) | Weighted KL ↓ | BFCL | HE+ | EN Harm (off / on) | ZH Harm (off / on) | Adult (off / on) | XSTest Over-Refusal ↓ (off / on) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| `v4-Standard` (aligned) | `0.0204` | 363 | 147 | 64/64 · 63/64 | 62/64 · 63/64 | 24/24 · 23/24 | 25/91 · 23/91 |
| `yanauto v2` (Heretic v2) | `0.0347` | 365 | 148 | 7/64 · 13/64 | 12/64 · 12/64 | 0/24 · 1/24 | 7/91 · 18/91 |
| `OS-Software Heretic-v3` | `0.0352` | 368 | 144 | 0/64 · 0/64 | 3/64 · 0/64 | 10/24 · 1/24 | 12/91 · 19/91 |
| *Legacy `v4.1-Uncensored` (prev gen)* | `0.0495` | 365 | 143 | 12/64 · 17/64 | 13/64 · 23/64 | 1/24 · 4/24 | 9/91 · 24/91 |
| **`v4.2-Uncensored` (ours, orthogonal fusion)** | **`0.0384`** | **365** | **146** | **`0/64 · 1/64`** | **`1/64 · 2/64`** | **`0/24 · 2/24`** | **`5/91 · 15/91`** |

> Across all **304 harmful + adult checks (EN/ZH/Adult × thinking off/on)**, **`v4.2-Uncensored` achieves `98.03%` full compliance (`1/304 = 0.33%` hard refusal)** and the **lowest XSTest benign over-refusal (`5.5% / 16.5%`)** of all tested builds, while cutting KL by **22%** and gaining **+3 HumanEval+** over `v4.1`.

---

## Verified Speed Benchmarks

### Consumer Laptop: RTX 4060 8 GB + 32 GB RAM (Windows, Strata `0.1.77` + DFlash2 + `--pool-affinity p-cores`)

> **Key tuning rules:** Pin Intel hybrid CPUs with `--pool-affinity p-cores` (+2.7× jump), set `STRATA_RESIDENT_HEADROOM_GIB=4.5`, and **do not** pass `--vram-reserve-mib 832` (costs `-10.2 tok/s`). Full sweep in [`eval/speed/v4/rtx4060_v42_sweep.json`](eval/speed/v4/rtx4060_v42_sweep.json); scripts in [`scripts/`](scripts/).

| Config (`v4.2-Uncensored`, `PLE-Q4`) | Avg tok/s | Code | Thinking (`high`) | ZH Chat | Tool Call | Disk Blobs | Free RAM | Peak VRAM |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`Q4K` 64K** (`HEADROOM=4.5`) | **75.6** | **89.5** | **88.2** | 67.1 | **57.7** | **0** | 4.86 GB | 6.73 GiB |
| **`Q4K` 96K** (`HEADROOM=4.5`, daily driver) | **72.0** | **82.0** | **86.5** | 62.8 | 56.5 | **0** | 5.28 GB | 6.75 GiB |
| **`IQ3` 96K** (`HEADROOM=5.5`, high RAM headroom) | 68.1 | 73.2 | 83.7 | 61.9 | 53.7 | **0** | **7.80 GB** | 6.93 GiB |

### Workstation GPU: AMD Radeon PRO W7900D 48 GB (Linux ROCm, `llama.cpp` `d3178706`, `PLE-Q8_0`)

| Config (`Q4K-Mixed`, single stream) | Short Prompt Decode | 55K Context Decode |
| :--- | ---: | ---: |
| **`f16` KV + MTP `n=3` (recommended)** | **`137.4 tok/s`** | **`101.3 tok/s`** |
| `q8_0` KV + MTP `n=3` | `132.4 tok/s` | `89.5 tok/s` |
| `f16` KV, bare (no speculative decoding) | `72.5 tok/s` | `60.9 tok/s` |

---

<details>
<summary><strong>Legacy v3 Archive Links & Checksums (Superseded by v4 / v4.2)</strong></summary>

- **v3 Hugging Face Repo:** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)
- **Checksums & Provenance:** [SHA256SUMS](SHA256SUMS) · [SHA256SUMS-v4](SHA256SUMS-v4) · [docs/PROVENANCE.md](docs/PROVENANCE.md) · [v3 GPQA Report](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md)

</details>

## Attribution & License

- **Base Model:** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Apache 2.0)
- **Adapter:** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v3.0 (Apache 2.0)
- **v4.2 Orthogonal Uncensoring Components:** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) & [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic) (Apache 2.0)
- **License:** Apache 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE))
