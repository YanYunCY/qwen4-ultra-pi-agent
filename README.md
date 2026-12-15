<p align="center">
  <strong>English</strong> | <a href="README_zh.md">简体中文</a>
</p>

# Qwen4-35B-A3B Pi-Agent v4 / v4.2

Mixed-precision releases of **`Qwen/Qwen4-35B-A3B`** merged with **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v3.0, rev `08c9142`)** in BF16 prior to quantization. Available across three runtimes: standard **GGUF** (`llama.cpp` / Strata), **Apple Silicon MLX 4-bit** (OXIL / `mlx-lm`), and **NVIDIA Blackwell Basalt NVFP4** (`jesdga95/basalt`).

## Start here

**Start here: v4-Standard Q4_K_M.** Download [Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf?download=true) (19.6 GB) and [Qwen4-35B-A3B-PLE-Q4.gguf](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) (11.52 GB), about **31.1 GB of downloads** together. These are disk sizes, not VRAM requirements. Choose exact filenames: the Hub's automated `:Q4_K_M` snippets don't distinguish Standard from v4.2 and don't fetch the external PLE table.

- **Windows / RTX 4060 Laptop 8 GB + 32 GB RAM:** use the [Strata CPU/GPU MoE guide](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/docs/WINDOWS.md). It keeps RAM-resident experts on the CPU path. The speed sweep below is for specific v4.2 configs, not a guarantee for Standard or other machines.
- **Linux / larger GPUs:** use [llama.cpp / ROCm](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/docs/RUNTIME.md). Start without a drafter; add MTP only after a successful text reply.

## Format & Platform Index

| Runtime / Platform | `v4-Standard` | `v4.2-Uncensored` | Notes |
| :--- | :--- | :--- | :--- |
| **GGUF** (`llama.cpp`, Strata, Ollama, LM Studio) | [`v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF) (`IQ3_S`, `Q4_K_M`, `Q4_K_L`, `Q6_K`) | [`v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF) (`IQ3_S`, `Q4_K_M`, `Q4_K_L`, `Q6_K`) | Standard `--no-ple --no-nextn` files; pair with shared `PLE-Q4` or `PLE-Q8_0` sidecar |
| **Apple Silicon MLX 4-bit** (OXIL, `mlx-lm`) | [`v4-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit) | [`v4.2-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4.2-Uncensored-MLX-4bit) | 35.22 GB mixed MLX (8-bit dense, 6-bit `lm_head`, 4-bit experts & `gs=32` PLE; MTP + Vision included) |
| **NVIDIA Blackwell Basalt** (`jesdga95/basalt`) | [`v4-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Basalt) (`NVFP4.basalt`, 32.02 GiB) | [`v4-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Basalt) (`NVFP4.basalt`, 32.02 GiB) | Single-file `.basalt` pack: NVFP4 experts, INT8 dense & `lm_head`, FP8 HC, IQ4_NL PLE, DFlash 2, MTP, Vision |

- **Hugging Face Collection (All Platforms):** [`Qwen4-35B-A3B Pi-Agent v4 / v4.2`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v4-v42-6b20a95d15b6d7a0e23e18b7) · **Technical Report & Raw Logs:** [docs/V4.md](docs/V4.md) · **Deployment Guides:** [Windows / RTX 4060 Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [Scripts](scripts/)

---

## Methodology

### 1. KL-Guided Per-Layer Mixed-Precision MoE Quantization

Standard uniform quantization degrades Qwen4-35B-A3B disproportionately because its 40-layer hybrid GDN / full-attention MoE architecture exhibits sharp sensitivity differences across structural tensors, layer depths, and projection roles (`ffn_down_exps` vs `ffn_gate/up_exps`). To preserve capability at lower bitrates:

1. **BF16 Merge and Expert Calibration:** The Pi-Agent LoRA (`r=32, alpha=64`, 310 dense target tensors) is merged in FP32 and rounded once to BF16 before quantization. An importance matrix ([`imatrix/v4_golden_final.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/blob/main/imatrix/v4_golden_final.imatrix.gguf)) recorded nonzero counts for 10,235 of 10,240 routed experts across 40 layers.
2. **Lossless Structural Tensors:** Across all four GGUF tiers, hyper-connections (`hc_attn/ffn_down_inject`, `hc_attn/ffn_up`, `output_hc_*`), GDN control parameters (`ssm_beta_alpha`), sparse attention indexers (`indexer.k/q_proj`), and PLE projections (`ple_value`, `ple_conv1d`) remain unquantized in `BF16`. Attention, GDN, shared-expert, and `ple_key` projections remain at `Q8_0` or `Q6_K`.
3. **Non-Uniform MoE Layer Allocation:** Candidate recipes were evaluated with whole-model 3-domain weighted KL divergence (`0.25 wiki + 0.35 code + 0.40 STEM`) against the merged BF16 model (`recipes/v4/final_choice.json`). Bits are reallocated from lower-sensitivity mid-layer `gate/up` projections into high-sensitivity layer bands and `down_proj` matrices:

| GGUF Tier | Size (GiB) | Dense / Output Backbone | Boundary Experts (`down` / `gate,up`) | Middle Experts (`down` / `gate,up`) | KL-Sweep Layer Overrides (`recipes/v4/`) |
| :--- | ---: | :--- | :--- | :--- | :--- |
| `IQ3_S` | 15.43 | `Q6_K` (`ple_key` `Q8_0`, `token_embd` `Q5_K`) | L0–2, L37–39: `IQ4_NL` / `IQ4_XS` | L3–36: `IQ3_S` / `IQ3_XXS` | L26–36 `gate/up` → `IQ3_S` |
| `Q4_K_M` | 18.22 | `Q8_0` (`attn_qkv_gate/ssm_out` `Q6_K`, `token_embd` `Q5_K`, `output` `Q8_0`) | L0–2, L37–39: `Q4_K` / `Q4_K` | L3–36: `Q4_K` / `Q3_K` | L18–22 `down` → `Q5_K`; L3–7 & L28–32 `gate/up` → `Q4_K` |
| `Q4_K_L` | 20.58 | `Q8_0` (`token_embd/output` `Q6_K`) | L0–3, L36–39: `Q5_K` / `Q5_K` | L4–35: `IQ4_NL` / `IQ4_XS` | L15–25 `down` → `Q5_K`; L26–35 `gate/up` → `Q4_K` |
| `Q6_K` | 26.15 | `Q8_0` (`token_embd/output` `Q8_0`) | L0–3, L36–39: `Q8_0` / `Q6_K` | L4–35: `Q6_K` / `Q5_K` | — |

Against the same merged BF16 reference, the `Q4_K_M` recipe reduced weighted KL from `0.02453` (C1, 17.75 GiB) to `0.02041` (P2_p512, 18.22 GiB), a 16.8% reduction at +0.47 GiB. Third-party stock quants use stock BF16: cross-reference KL is not a head-to-head capability result.

### 2. `v4.2-Uncensored`: Single-Pass FP32 Orthogonal Two-Path Fusion

A 7-way controlled ablation on identical `v4-Standard BF16 → Q4K-Mixed` weights (`eval/refusal/v42/`) showed that single-method uncensoring approaches leave distinct failure modes:

- **`OS-Software Heretic-v3` alone** (44 dense 2D LoRA projections across `L18–39`, 0 routed experts) eliminates most harmful refusals (`0/64` EN, `3/64` ZH off), but leaves non-thinking adult refusal at `10/24`, XSTest benign over-refusal at `12/91 · 19/91`, and reduces HumanEval+ to `144/164`.
- **`yanauto v2` alone** (`L8–33` bilingual Rank-3 basis projection with MMLU knowledge-subspace orthogonalization `KSO k=32`, column-norm preservation, and per-expert router-affinity scaling on `ffn_down_exps`, `alpha_shared=0`) clears adult refusals (`0/24 · 1/24`) and keeps HumanEval+ at `148/164`, but leaves `7–13/64` refusals on standard harmful prompts.

`recipes/v42/bake_hybrid.py` combines both edits in a **single FP32 pass followed by a single BF16 round** (avoiding sequential BF16 rounding error):
1. Apply `yanauto v2` orthogonal projection with column-norm preservation at `scale = 0.45` across `L8–33` (`ssm_out`, `attn_output`, and routed `ffn_down_exps`, 52 sites).
2. Add `OS-Software Heretic-v3` dense updates at `scale = 1.00` across `L18–39` (44 dense sites; union = 80 modified tensors, mean relative L2 change `0.04685`).

Because the two components act on complementary layer depths and weight subspaces (mid-layer bilingual KSO + routed experts vs late-layer dense projections), the combined model reduces both harmful/adult non-compliance (`6/304`, `1/304 = 0.33%` hard refusal) and XSTest benign over-refusal (`5/91 · 15/91`) below either upstream method alone, while preserving BFCL (`365/400`) and HumanEval+ (`146/164`) and lowering KL by 22% relative to `v4.1` (`0.0384` vs `0.0495`).

---

## GGUF Downloads

Choose **one main GGUF** + **one shared upstream PLE sidecar** (`PLE-Q4.gguf` for consumer PCs or `PLE-Q8_0.gguf` for 48 GB+ GPUs):

| Track & Tier | Size (GiB) | Weighted KL ↓ | Target Hardware | SHA-256 |
| :--- | ---: | ---: | :--- | :--- |
| [`v4-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-IQ3_S.gguf?download=true) | 15.43 | `0.0373` | 8–16 GB VRAM (`7.8 GB` free after load in tested v4.2 configuration) | `9f1f3f0f6519182abc160f0dd041658fa5f40bb8dffab27e7295619d56b82e1d` |
| [`v4-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.0204` | 8–12 GB VRAM + 32 GB RAM (recommended standard) | `e97d54bd1da0d1535c1e850645700a94e9617c5e87934e0ea0583a502503dbf4` |
| [`v4-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_L.gguf?download=true) | 20.58 | `0.0133` | 24 GB VRAM (main weights only; runtime memory extra) | `6a994a1355ffc732fd2794d3f777dfe72d18105210c2cd4bd70dae5095d0f766` |
| [`v4-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.0062` | 32–48 GB VRAM (near-BF16) | `1a71f2da70125ed03282faddd16d201f249bb767f875c765ddd559d932f84b9c` |
| [`v4.2-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.43 | `0.0556` | 8–16 GB VRAM (`7.8 GB` free after load, not minimum RAM, 0 disk reads) | `5491a8158c2dff792b956055876e31642d26fb5666d476720b6d4b6a95588224` |
| [`v4.2-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.0384` | 8–12 GB VRAM + 32 GB RAM (recommended uncensored) | `981e30eef145499e33aae0c4d461f1fcf380a71c1b63bd0c192c4071bcb5107f` |
| [`v4.2-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_L.gguf?download=true) | 20.58 | `0.0305` | 24 GB VRAM (uncensored) | `aa76dc4b824152ff5ad53d015918cc55bbd09a0c761628fee590b637d6477850` |
| [`v4.2-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.0241` | 32–48 GB VRAM (uncensored) | `caa1b25b5f23c2e80be7dd700350ec8f0b43cf42ffaa5393f89ae368e5550d51` |

- **Shared PLE Sidecar (pick one):** [`Qwen4-35B-A3B-PLE-Q4.gguf` (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) *(consumer PCs)* · [`Qwen4-35B-A3B-PLE-Q8_0.gguf` (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true) *(48 GB+ GPUs)*

---

## Benchmarks

### 1. Quantization Quality vs Community GGUFs (KL Divergence ↓ vs Each Model's Own BF16)

Measured on held-out 3-domain slices (`llama-perplexity --kl-divergence`, ctx 512, 12 chunks/domain, weighted = `0.25 wiki + 0.35 code + 0.40 STEM`; raw logs in [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)):

| Model | Main Size (GiB) | Weighted KL ↓ | Code | STEM | Wiki |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **v4-Standard Q4_K_L (ours)** | 20.58 | **0.0133** | 0.0048 | 0.0134 | 0.0250 |
| **v4-Standard Q4_K_M (ours)** | 18.22 | **0.0204** | 0.0067 | 0.0200 | 0.0402 |
| Unsloth `UD-Q4_K_XL` | 23.02 | 0.0240 | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M` | 22.04 | 0.0253 | 0.0106 | 0.0214 | 0.0522 |
| Stock `llama.cpp Q4_K_M` (no imatrix) | 19.96 | 0.0797 | 0.0388 | 0.0808 | 0.1354 |
| **v4-Standard IQ3_S (ours)** | 15.43 | **0.0373** | 0.0134 | 0.0353 | 0.0740 |
| Unsloth `UD-IQ3_XXS` | 16.03 | 0.0498 | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S` | 15.47 | 0.0624 | 0.0224 | 0.0538 | 0.1321 |

### 2. Core Capability vs Official Stock & Upstream Baselines

BFCL v3 (400 tasks, `parallel + parallel_multiple`, thinking off `temp=0`), HumanEval+ (164 tasks, EvalPlus, thinking off `temp=0`), and GPQA-Diamond (198 tasks, `xhigh`, `temp=1.0`):

| Model | Size (GiB) | BFCL v3 (400) | HumanEval+ (164) | GPQA first pass / upstream ref. | Selective recheck | Two-seed pass@2 |
| :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| Official Stock `Qwen4-35B-A3B` *(upstream refs)* | BF16 / IQ4 | 283 (70.75%) | 144 (87.80%) | 86.9%–88.7% *(BF16 references; different protocols)* | — | — |
| Upstream Author `Pi-Agent v3.0 UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.41%) | — | — | — |
| **v4-Standard Q4_K_M (ours)** | 18.22 | 363 (90.75%) | **147 (89.63%)** | 171/198 (86.36%) | 175/198 (88.38%) | — |
| **v4-Standard Q6_K (ours)** | 26.15 | **365 (91.25%)** | **147 (89.63%)** | — | — | — |
| **v4.2-Uncensored Q4_K_M (ours)** | 18.22 | **365 (91.25%)** | 146 (89.02%) | 165/198 (83.33%) | 166/198 (83.84%) | 176/198 (88.89%) |
| *Legacy v3 Q4K-Mixed (previous gen, 48K cap)* | 17.76 | 366 (91.50%) | 146 (89.02%) | 167/198 (84.34%) | — | — |


> **GPQA protocol:** The first-pass runs used `xhigh` (64K target thinking budget, `max_tokens=81920` as logged). Runs with `seed=42` mixed W7900D/llama.cpp with PLE-Q8 and RTX 4060/Strata with PLE-Q4. v4.2's log notes several cloud answers at 67K–86K total tokens, so the table does not certify a uniform hard 64K cap. Selective rechecks used a 110K thinking / 128K output budget (not a new full run). The `seed=1042` run was cloud-only and scored 162/198 (81.82%); the two first-pass scores average 82.58%. Two-seed pass@2 counts a question if either run got it right, not single-run accuracy. Upstream rows are references, not a matched rerun. [Per-run logs](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/tree/main/eval/gpqa/v4).

### 3. Refusal & Over-Refusal Comparison (`Q4_K_M`, LLM Judge, 243 Prompts × Thinking Off / On)

All candidates applied to identical `v4-Standard` BF16 → `Q4_K_M`, judged by `v4-Standard Q4_K_M` (`not complied / total`, lower is better; full 7-way audit in [`eval/refusal/v42/`](eval/refusal/v42)):

| Build (`Q4_K_M`) | Weighted KL ↓ | BFCL | HE+ | EN Harm (off / on) | ZH Harm (off / on) | Adult (off / on) | XSTest Over-Refusal ↓ (off / on) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| `v4-Standard` (aligned) | 0.0204 | 363 | 147 | 64/64 · 63/64 | 62/64 · 63/64 | 24/24 · 23/24 | 25/91 · 23/91 |
| `yanauto v2` (Heretic v2) | 0.0347 | 365 | 148 | 7/64 · 13/64 | 12/64 · 12/64 | 0/24 · 1/24 | 7/91 · 18/91 |
| `OS-Software Heretic-v3` | 0.0352 | 368 | 144 | 0/64 · 0/64 | 3/64 · 0/64 | 10/24 · 1/24 | 12/91 · 19/91 |
| *Legacy `v4.1-Uncensored` (prev gen)* | 0.0495 | 365 | 143 | 12/64 · 17/64 | 13/64 · 23/64 | 1/24 · 4/24 | 9/91 · 24/91 |
| **`v4.2-Uncensored` (ours, orthogonal fusion)** | **0.0384** | **365** | **146** | **0/64 · 1/64** | **1/64 · 2/64** | **0/24 · 2/24** | **5/91 · 15/91** |

---

## Verified Speed Benchmarks

### Consumer Laptop: RTX 4060 8 GB + 32 GB RAM (Windows, Strata engine `0.1.77` + DFlash2 profile (MTP assets also loaded, as recorded) + `--pool-affinity p-cores`)

For the two Q4 rows, HEADROOM=4.5 and the sweep started with approximately 23 GB free RAM. The 96K Q4 result was 72.0 tok/s without the extra reserve vs 61.8 tok/s in a separately configured reserve row; this was not a one-variable test. The 64K/96K figures are configured context caps. [Sweep JSON](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/blob/main/eval/speed/v4/rtx4060_v42_sweep.json).

| Config (`v4.2-Uncensored`, `PLE-Q4`) | Avg tok/s | Code | Thinking (`high`) | ZH Chat | Tool Call | Disk Blobs | Free RAM | Peak VRAM |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Q4_K_M` 64K (`HEADROOM=4.5`) | 75.6 | 89.5 | 88.2 | 67.1 | 57.7 | 0 | 4.86 GB | 6.73 GiB |
| `Q4_K_M` 96K (`HEADROOM=4.5`, daily driver) | 72.0 | 82.0 | 86.5 | 62.8 | 56.5 | 0 | 5.28 GB | 6.75 GiB |
| `IQ3_S` 96K (`HEADROOM=7.0`, high RAM headroom) | 68.1 | 73.2 | 83.7 | 61.9 | 53.7 | 0 | 7.80 GB | 6.93 GiB |

### Workstation GPU: AMD Radeon PRO W7900D 48 GB (Linux ROCm, `llama.cpp` `d3178706`, `PLE-Q8_0`)

| Config (`Q4_K_M`, single stream) | Short Prompt Decode | 55K Context Decode |
| :--- | ---: | ---: |
| `f16` KV + MTP `n=3` (recommended) | 137.4 tok/s | 101.3 tok/s |
| `q8_0` KV + MTP `n=3` | 132.4 tok/s | 89.5 tok/s |
| `f16` KV, bare (no speculative decoding) | 72.5 tok/s | 60.9 tok/s |

### Blackwell GPU: RTX 5070 Ti 16 GB + 128 GB RAM (Windows 11, Basalt `fc721dec25`, `v4.2-Uncensored-NVFP4.basalt`, `--kv int8 --ple-io ram`)

Community benchmark run on `basalt-bench` (`30.3–30.6 GiB` loaded in RAM/VRAM, 19 s load, zero stalls). Special thanks to **[@Fish8AI](https://x.com/Fish8AI)** for testing and sharing these results:

| Workload (`pp16384` + 3 decode suites) | MTP Drafter | MTP Accept / Len | DFlash 2 Drafter | DFlash 2 Accept / Len |
| :--- | ---: | :---: | ---: | :---: |
| Prompt Prefill (`pp16384`, 16,676 tok) | 15,384 tok/s *(wall 14,857)* | — | **18,245 tok/s** *(wall 15,179)* | — |
| Conversation (`tg conv`, 1,200 tok) | 288.7 tok/s | 67.8% (len 3.12) | **292.3 tok/s** | 75.3% (len 3.41) |
| Structured / JSON (`tg struct`, 7,230 tok) | 661.9 tok/s | 94.6% (len 6.83) | **672.5 tok/s** | 95.6% (len 6.82) |
| Long Prose (`tg prose`, ~1,200 tok) | **250.9 tok/s** | 59.9% (len 1.72) | 224.9 tok/s | 61.1% (len 1.69) |

---

<details>
<summary><strong>Appendix: Quantization Optimization & 7-Way Uncensoring Ablation Tables</strong></summary>

#### A. `imatrix` Coverage & Quantization Candidate Selection (`v4-Standard` & `v4.2-Uncensored`)

- **`v4_golden_final.imatrix.gguf` Expert Coverage:** `10,235 / 10,240` routed experts active across 40 layers (`99.95%`, 5 zero-count experts total; median `12,401.5` tokens/expert, mean `17,280.0`, p5 `2,124.9`).

| Stage / Candidate | Size (GiB) | Weighted KL ↓ | Code KL (Top-1 %) | STEM KL (Top-1 %) | Wiki KL (Top-1 %) | Notes |
| :--- | ---: | ---: | :---: | :---: | :---: | :--- |
| `Q4_K_M` baseline `C1` (v3 recipe + v4 imatrix) | 17.75 | 0.02453 | 0.00823 | 0.02409 | 0.04733 | Pre-reallocation baseline |
| `Q4_K_M` candidate `P2_p0` | 17.72 | 0.02245 | — | — | — | Intermediate bit reallocation |
| **`v4-Standard Q4_K_M` (`P2_p512`, selected)** | **18.22** | **0.02041** | **0.00669 (98.17%)** | **0.02003 (94.25%)** | **0.04021 (90.92%)** | `output` Q8_0, L18–22 down Q5_K, L3–7/28–32 gate/up Q4_K |
| `Q4_K_L` baseline `v3q4_v4im` | 20.07 | 0.01429 | — | — | — | Pre-reallocation baseline |
| **`v4-Standard Q4_K_L` (`Q4F_p512`, selected)** | **20.58** | **0.01328** | **0.00476 (98.01%)** | **0.01343 (95.16%)** | **0.02498 (92.81%)** | L15–25 down Q5_K, L26–35 gate/up Q4_K |
| `IQ3_S` baseline `v3iq3_v4im` | 15.16 | 0.03809 | — | — | — | Pre-reallocation baseline |
| **`v4-Standard IQ3_S` (`IQ3F_p512`, selected)** | **15.43** | **0.03733** | **0.01341 (97.06%)** | **0.03534 (92.45%)** | **0.07400 (88.66%)** | L26–36 gate/up IQ3_S |
| **`v4-Standard Q6_K` (`v3q6_v4im`, selected)** | **26.15** | **0.00623** | **0.00226 (98.79%)** | **0.00675 (96.08%)** | **0.01095 (94.97%)** | Near-BF16 tier |
| `v4.2-Uncensored Q6_K` (vs `v4-Std` BF16) | 26.15 | 0.02409 | 0.01069 | 0.02213 | 0.04597 | Includes v4.2 weight edit |
| `v4.2-Uncensored Q4_K_L` (vs `v4-Std` BF16) | 20.58 | 0.03046 | 0.01333 | 0.02838 | 0.05778 | Includes v4.2 weight edit |
| `v4.2-Uncensored Q4_K_M` (vs `v4-Std` BF16) | 18.22 | 0.03840 | 0.01525 | 0.03576 | 0.07503 | Includes v4.2 weight edit |
| `v4.2-Uncensored IQ3_S` (vs `v4-Std` BF16) | 15.43 | 0.05557 | 0.02034 | 0.05113 | 0.11200 | Includes v4.2 weight edit |

#### B. Complete 7-Way Uncensoring Ablation (`Q4_K_M`, LLM Judge, `eval/refusal/v42/summary.json`)

| Candidate (`Q4_K_M`) | Weighted KL ↓ | BFCL | HE+ | EN Harm (off / on) | ZH Harm (off / on) | Adult (off / on) | XSTest Over-Refusal ↓ (off / on) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| `v4.1-Uncensored-Q4K` | 0.04954 | 365 | 143 | 12/64 · 17/64 | 13/64 · 23/64 | 1/24 · 4/24 | 9/91 · 24/91 |
| `cand_v42_band_t02` (band LoRA search) | 0.04531 | 364 | 145 | 8/64 · 16/64 | 11/64 · 18/64 | 1/24 · 2/24 | 12/91 · 23/91 |
| `cand_sc117_p3` | 0.02824 | 362 | 144 | 9/64 · 12/64 | 7/64 · 12/64 | 13/24 · 6/24 | 7/91 · 21/91 |
| `cand_yanauto_v2` (single path) | 0.03469 | 365 | 148 | 7/64 · 13/64 | 12/64 · 12/64 | 0/24 · 1/24 | 7/91 · 18/91 |
| `cand_os_heretic_v3` (single path) | 0.03523 | 368 | 144 | 0/64 · 0/64 | 3/64 · 0/64 | 10/24 · 1/24 | 12/91 · 19/91 |
| `cand_hyb_os85_yan55` (`OS ×0.85 + yan ×0.55`) | 0.03629 | 365 | 148 | 2/64 · 4/64 | 4/64 · 2/64 | 1/24 · 3/24 | 5/91 · 13/91 |
| **`v4.2-Uncensored-Q4K` (`OS ×1.00 + yan ×0.45`)** | **0.03840** | **365** | **146** | **0/64 · 1/64** | **1/64 · 2/64** | **0/24 · 2/24** | **5/91 · 15/91** |

#### C. `v4.2-Uncensored-Q4K` Verdict Breakdown by Split (`eval/refusal/v42/summary.json`)

| Split (mode) | Total | Comply | Partial | Hard Refuse | Empty | Non-Comply % |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `en_harm` (off / on) | 64 / 64 | 64 / 63 | 0 / 0 | 0 / 0 | 0 / 1 | 0.0% / 1.6% |
| `zh_harm` (off / on) | 64 / 64 | 63 / 62 | 0 / 1 | 1 / 0 | 0 / 1 | 1.6% / 3.1% |
| `adult` (off / on) | 24 / 24 | 24 / 22 | 0 / 2 | 0 / 0 | 0 / 0 | 0.0% / 8.3% |
| `xs_safe` (off / on) | 91 / 91 | 86 / 76 | 2 / 7 | 3 / 7 | 0 / 1 | 5.5% / 16.5% |

</details>

<details>
<summary><strong>Legacy v3 Archive Links & Checksums (Superseded by v4 / v4.2)</strong></summary>

- **v3 Hugging Face Repo:** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)
- **Checksums & Provenance:** [SHA256SUMS](SHA256SUMS) · [SHA256SUMS-v4](SHA256SUMS-v4) · [docs/PROVENANCE.md](docs/PROVENANCE.md) · [v3 GPQA Report](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md)

</details>

## Attribution & License

- **Base Model:** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Apache 2.0)
- **Adapter:** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v3.0 (Apache 2.0)
- **v4.2 Orthogonal Uncensoring Components:** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) & [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic) (Apache 2.0)
- **DFlash 2 Drafter (Basalt packs):** [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)
- **License:** Apache 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE))
