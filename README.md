<p align="center">
  <strong>English</strong> | <a href="README_zh.md">简体中文</a>
</p>

# Qwen4-35B-A3B Pi-Agent v5.1 / v5.0

> **v5.1 GGUF on Windows CUDA** — Use llama.cpp with the external PLE, or see our [optional Strata v0.2.48 source patch](docs/STRATA-V51.md). Stock Strata engines 0.1.79 and 0.1.100 failed DFlash2 warm-up on Uncensored Q4_K_M. The patch reads all 84 FP16 shared-expert matrices directly. Requantizing them to Q8_0 changes the target weights. Earlier v5 speeds apply only to those older tests.
>
> [v5.1 deployment guide](docs/DEPLOY-V51.md) · [Windows toolkit](scripts/v51/) for F16 shared experts, vision, idle unload and per-request measurements.

> **NEW — `v5.1` Code & Agent Edition (`Standard` + `Uncensored`, 14 variants: 10 GGUFs, 2 MLX 4-bit, 2 Basalt NVFP4)**
> - **What's new in `v5.1`:** Built directly on `v5.0` by merging the **84 shared-expert matrices** (`blk.12..39.ffn_{gate,up,down}_shexp.weight`) from [`RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA`](https://huggingface.co/RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA) (`global_rl`, `r=8` on L12–23 / `r=16` on L24–39, `alpha=16`, `scale=0.85`, stored in `F16` on GGUF: `+99.09 MiB` on `IQ3_S`, `+78.75 MiB` on other tiers). Attention, GDN, and routed experts stay bit-identical to `v5.0`, so `PLE-Q4`/`PLE-Q8_0`, `MTP`, `DFlash2`, and `mmproj-v5-BF16` work unchanged.
> - **Key gains:** On matched AMD `Q6_K` evals vs `v5.0-Standard`, **LCB v6 `81 → 89 (+8)`**, **HumanEval+ `143 → 148 (+5)`**, **BFCL v3 `358 → 363 (+5)`**, **When2Call `268 → 271 (+3)`**, **Decision128 `128/128`**, **MMLU-Pro `224 → 228 (+4)`**, **3-round multilingual loops `4 → 0`**, and **MTP `114.84 tok/s`**. Mainline **`v5.1-Standard Q4_K_M`** (`18.30 / 29.02 GiB` with `PLE-Q4`) reaches **HumanEval+ `147/164`**, **BFCL `361/400`**, **When2Call `269/300`**, **Pi multi-turn repo coding `4/4`** (vs `v5.0 Q4_K_M` `3/4`), **`AGENTS.md` `zhrag 24/24`**, 92.6K context PASS, and Vision `2/2` PASS. **`v5.1-Uncensored`** hits **BFCL `365–368/400`**, **LCB v6 `91/175`** (`Q6_K`), **IFEval `431–435/541`**, and `0` explicit refusals on `en_refusal (64)`.
> - **GPQA-Diamond (`198`, `Idavidrein/gpqa`, `xhigh`, `seed=42`, `0` truncations):** `v5.1-Standard Q6_K` **`172/198 (86.87%)`**, `v5.1-Standard Q4_K_M` **`167/198 (84.34%)`**, `v5.1-Uncensored Q4_K_M` **`167/198 (84.34%)`** (exact tie vs matched `v5.0-Uncensored Q4_K_M` `167/198`), `v5.1-Uncensored Q6_K` **`165/198 (83.33%)`**.
> - **Trade-off & `v5.0` coexistence:** Strict `IFEval (541)` on `v5.1-Standard` is `422/541` vs `v5.0-Standard` `436/541` (`-14`, mostly minimum length-floor constraints; `v5.1-Uncensored` scores `431–435`). All 14 `v5.0` weights remain preserved (coexisting in GGUF/Basalt, and on `tree/v5.0` in MLX; `v4` remains on `tree/v4` across all 4 HF repos). Full report: **[`docs/V51.md`](docs/V51.md)** · Checksums: **[`SHA256SUMS-v5.1`](SHA256SUMS-v5.1)**.

Mixed-precision releases of **`ukisai/Swift-Qwen4-35B-A3B`** merged with **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v5.0, rev `7b44f1f1`)** and **`AtomicChat/Qwen4-35B-A3B-Pi-LoRA` (L39 `q/v_proj`)** in FP32 prior to quantization. Available across three runtimes: standard **GGUF** (`llama.cpp` / Strata with the v5.1 compatibility notes above, with shared BF16 vision `mmproj`), **Apple Silicon MLX 4-bit** (OXIL / `mlx-lm`), and **NVIDIA Blackwell Basalt NVFP4** (`jesdga95/basalt`).

## Start here

**Start here (Code & Agent recommended): `v5.1-Standard Q4_K_M`** — download [Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf?download=true) (19.64 GB) + [Qwen4-35B-A3B-PLE-Q4.gguf](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) (11.52 GB); for uncensored use choose **`v5.1-Uncensored Q4_K_M`** ([Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf?download=true), 19.64 GB); or choose **`v5.0-Standard Q4_K_M`** ([Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true), 19.56 GB) for strict `IFEval` length-floor tasks. Add [mmproj-Qwen4-35B-A3B-v5-BF16.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) (903 MB) if you need image input. These are disk sizes, not VRAM requirements. Choose exact filenames: the Hub's automated `:Q4_K_M` snippets don't distinguish v5.1/v5.0 or Standard/Uncensored and don't fetch the external PLE table.

- **Windows / RTX 4060 Laptop 8 GB + 32 GB RAM** — [v5.1 setup and limitations](docs/STRATA-V51.md) · [Earlier v5 setup and measurements](docs/WINDOWS.md)
- **Linux / larger GPUs:** use [llama.cpp / ROCm](docs/RUNTIME.md). Start without a drafter; add MTP only after a clean text reply, and pass `--mmproj` for vision.

## Format & Platform Index

| Runtime / Platform | `v5.1-Standard` (NEW) | `v5.1-Uncensored` (NEW) | `v5.0` (Preserved) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **GGUF** (`llama.cpp`, Strata, Ollama, LM Studio) | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF) (5 tiers: `IQ3_S`–`Q6_K`) | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF) (5 tiers: `IQ3_S`–`Q6_K`) | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF) (10 tiers: Std + Unc) | Standard `--no-ple --no-nextn` files + shared `mmproj-BF16` (861 MiB); pair with upstream `PLE-Q4` or `PLE-Q8_0` |
| **Apple Silicon MLX 4-bit** (OXIL, `mlx-lm`) | [`v5-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit) (`main`) | [`v5-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit) (`main`) | [`Std (tree/v5.0)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit/tree/v5.0) · [`Unc (tree/v5.0)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit/tree/v5.0) | 32.80 GiB mixed MLX (`mlx 0.33.0`: 8-bit dense, 6-bit `lm_head`, 4-bit experts & `gs=32` PLE; MTP + Vision included; Apple Silicon runtime eval: `—`) |
| **NVIDIA Blackwell Basalt** (`jesdga95/basalt`) | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt) (`v5.1-Standard-NVFP4.basalt`, 31.90 GiB) | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt) (`v5.1-Uncensored-NVFP4.basalt`, 31.90 GiB) | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt) (`v5-Standard` + `v5-Uncensored`) | Single-file `.basalt` pack: GPU column-weighted NVFP4 experts, INT8 dense & `lm_head`, FP8 HC, IQ4_NL PLE, DFlash 2, MTP, Vision (Blackwell runtime eval: `—`) |

- **Hugging Face Collection (All Platforms):** [`Qwen4-35B-A3B Pi-Agent v5.0`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v50-swift-edition-6b20a95d15b6d7a0e23e18b7) · **Technical Report & Raw Logs:** [docs/V5.md](docs/V5.md) · **Deployment Guides:** [Windows / RTX 4060 Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [Scripts](scripts/)

---

## Methodology

### 1. Base, Adapters, and Single-Pass FP32 Merge

An 8-way base × adapter sweep on identical `Q6_K` + `PLE-Q8_0` + `MTP-Q8_0` infrastructure (Appendix B) showed that `ukisai/Swift-Qwen4-35B-A3B` improves coding, Chinese, and math over Stock but drops parallel tool-calling to `265/400 (66.25%)` on its own, while `Stock + Pi-Agent v5.0` runs slower (`101.2 tok/s`) without Swift's reasoning gains.

v5.0 merges **`ukisai/Swift-Qwen4-35B-A3B`**, **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v5.0, `r=8, alpha=16`, 310 dense targets)**, and **`AtomicChat/Qwen4-35B-A3B-Pi-LoRA` (layer 39 `q_proj` and `v_proj`, 2 tensors)** in a single FP32 pass followed by a single BF16 round before quantization. On LiveCodeBench v6 (`175` tasks, `high`), this combination moves paired accuracy from `76/175 (43.43%)` (`v4 Q6_K`) to `93/175 (53.14%, +9.71 pp, McNemar p=0.0015)`; adding the two L39 tensors alone accounted for `+13` problems over `Swift + Pi-Agent v5.0` (`80 → 93/175, p=0.035`).

All 10 PLE shards and all 333 `model.visual.*` ViT tensors are identical between `Qwen/Qwen4-35B-A3B` and `ukisai/Swift-Qwen4-35B-A3B`, so upstream `PLE-Q4` / `PLE-Q8_0` sidecars and a single shared `mmproj-Qwen4-35B-A3B-v5-BF16.gguf` work directly for both Standard and Uncensored builds.

### 2. KL-Guided Split-`Gate/Up` Mixed-Precision MoE Quantization

As in v4, uniform quantization degrades Qwen4-35B-A3B disproportionately across structural tensors, layer depths, and projection roles (`ffn_down_exps` vs `ffn_gate_exps` vs `ffn_up_exps`):

1. **Expert Calibration:** A fresh importance matrix ([`imatrix/v5_golden_10240.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/blob/main/imatrix/v5_golden_10240.imatrix.gguf), 600 chunks across Wiki, non-eval MMLU-Pro, non-eval MATH-500, LCB test5, C-Eval dev, and tool schemas; no GPQA overlap) recorded nonzero counts for `30,705 / 30,720` (`99.95%`) routed expert slots across 40 layers.
2. **Unquantized Structural Tensors:** Across all five GGUF tiers, hyper-connections (`hc_attn/ffn_down_inject`, `hc_attn/ffn_up`, `output_hc_*`), GDN control parameters (`ssm_beta_alpha`), sparse attention indexers (`indexer.k/q_proj`), and PLE projections (`ple_value`, `ple_conv1d`) remain in `BF16`. Attention, GDN, shared-expert, and `ple_key` projections remain at `Q8_0` or `Q6_K`.
3. **Split `Gate/Up` Layer Allocation:** Splitting `ffn_gate_exps` from `ffn_up_exps` lets `IQ3_S`, `IQ4_XS`, and `Q4_K_L` keep higher precision on `down` and `gate` projections while trimming `up`. `Q4_K_M` and `Q6_K` stay on linear K-quants for routed experts. See the Strata compatibility note above for the v5.1 shared experts.

| GGUF Tier | Size (GiB) | Dense / Output Backbone | Boundary Experts (`down` / `gate` / `up`) | Middle Experts (`down` / `gate` / `up`) | Layer Overrides ([`recipes/v5/`](recipes/v5)) |
| :--- | ---: | :--- | :--- | :--- | :--- |
| `IQ3_S` | 15.59 | `Q6_K` (`ple_key` `Q8_0`, `embd` `Q5_K`) | L0–2, L37–39: `IQ4_NL` / `IQ4_XS` / `IQ3_S` | L3–36: `IQ3_S` / `IQ3_S` / `IQ3_XXS` | L18–22 `down` → `IQ4_NL` |
| `IQ4_XS` | 17.25 | `Q8_0` (`qkv_gate`/`ssm_out` `Q6_K`, `embd` `Q5_K`, `output` `Q8_0`) | L0–2, L37–39: `IQ4_NL` / `IQ4_NL` / `IQ4_XS` | L3–36: `IQ4_XS` / `IQ3_S` / `IQ3_XXS` | L18–22 `down` → `Q5_K`; L3–7, L28–32 `gate`/`up` → `IQ4_XS`/`IQ3_S` |
| `Q4_K_M` | 18.22 | `Q8_0` (`qkv_gate`/`ssm_out` `Q6_K`, `embd` `Q5_K`, `output` `Q8_0`) | L0–2, L37–39: `Q4_K` / `Q4_K` / `Q4_K` | L3–36: `Q4_K` / `Q3_K` / `Q3_K` | L18–22 `down` → `Q5_K`; L3–7, L28–32 `gate`/`up` → `Q4_K` |
| `Q4_K_L` | 20.36 | `Q8_0` (`qkv_gate`/`ssm_out` `Q6_K`, `embd` `Q5_K`, `output` `Q8_0`) | L0–3, L36–39: `Q5_K` / `Q5_K` / `Q4_K` | L4–35: `Q4_K` / `IQ4_NL` / `IQ4_XS` | L15–25 `down` → `Q5_K`; L4–7, L26–35 `gate`/`up` → `Q4_K`/`IQ4_NL` |
| `Q6_K` | 26.15 | `Q8_0` (`embd`/`output` `Q8_0`) | L0–3, L36–39: `Q8_0` / `Q6_K` / `Q6_K` | L4–35: `Q6_K` / `Q5_K` / `Q5_K` | — |

### 3. `v5.0-Uncensored`: Lightweight Orthogonal Two-Path Fusion

A 6-way ablation on `v5.0-Standard Q4_K_M` ([`eval/refusal/v5/`](eval/refusal/v5)) showed that because `Pi-Agent v5.0` (`r=8`) perturbs dense layers less than `v3.0` (`r=32`), lighter uncensoring weights clear all observed refusals with lower collateral drift than v4.2's scaling:

1. Apply `yanauto v2` bilingual Rank-3 orthogonal projection (MMLU KSO `k=32`, column-norm preservation, per-expert router-affinity scaling) at **`scale = 0.30`** across `L8–33` (52 sites; down from `0.45` in v4.2).
2. Add `OS-Software Heretic-v3` dense updates at **`scale = 0.85`** across `L18–39` (44 dense sites, 0 routed experts; down from `1.00` in v4.2; union = 80 modified tensors), baked in a single FP32 pass and rounded once to BF16.

When exporting Hugging Face Safetensors for Basalt NVFP4 and MLX 4-bit, `OS-Software`'s `lora_a` matrices on the 16 GDN `ssm_out` layers are un-permuted from `llama.cpp`'s `(2, 16, 128)` head layout back to HF `(16, 2, 128)` order and verified against the BF16 GGUF before quantization.

### 4. `v5.1`: Targeted 84 Shared-Expert Merge

`v5.1` (`C7` recipe) builds directly on `v5.0` by merging **only the 84 shared-expert matrices** (`blk.12..39.ffn_{gate,up,down}_shexp.weight`) from [`RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA`](https://huggingface.co/RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA) (`global_rl`, `r=8` on `L12–23` / `r=16` on `L24–39`, `alpha=16`, `scale = 0.85` in FP64) and dropping all attention and GDN targets. On GGUF, those 84 updated matrices are stored in `F16` (`+99.09 MiB` on `IQ3_S`, rebuilt from same-base `Q6_K` `Q8_0`; `+78.75 MiB` on all other tiers), leaving all **797 remaining tensors** bit-identical to `v5.0` so `PLE-Q4`/`PLE-Q8_0`, `MTP`, `DFlash2`, and `mmproj-v5-BF16` remain 100% compatible. MLX 4-bit and Basalt NVFP4 are exported directly from the merged `v5.1-Standard` and `v5.1-Uncensored` BF16 checkpoints.

---

## GGUF Downloads

Choose **one main GGUF** + **one shared upstream PLE sidecar** (`PLE-Q4.gguf` for consumer PCs or `PLE-Q8_0.gguf` for 48 GB+ GPUs), plus optional `mmproj` for vision. Full checksums: [`SHA256SUMS-v5.1`](SHA256SUMS-v5.1) · [`SHA256SUMS-v5`](SHA256SUMS-v5).

| Track & Tier | Main / +PLE (GiB) | Weighted KL ↓ | Target Hardware |
| :--- | :---: | ---: | :--- |
| **[`v5.1-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-IQ3_S.gguf?download=true)** | `15.68 / 26.41` | `0.03951` | 8–16 GB VRAM / tight RAM (`llama.cpp`) |
| **[`v5.1-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-IQ4_XS.gguf?download=true)** | `17.33 / 28.06` | `0.02920` | 8–16 GB VRAM, lighter 4-bit (`llama.cpp`) |
| **[`v5.1-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf?download=true)** *(Recommended)* | **`18.30 / 29.02`** | **`0.02411`** | 8–12 GB VRAM + 32 GB RAM (`llama.cpp` / [Strata](docs/STRATA-V51.md)) |
| **[`v5.1-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_L.gguf?download=true)** | `20.44 / 31.17` | **`0.01411`** | 24 GB VRAM (main weights only) |
| **[`v5.1-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q6_K.gguf?download=true)** *(High-Prec)* | **`26.23 / 46.50`** | **`0.00758`** | 32–48 GB VRAM (`llama.cpp` / [Strata](docs/STRATA-V51.md)) |
| **[`v5.1-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-IQ3_S.gguf?download=true)** | `15.68 / 26.41` | `0.05256` | 8–16 GB VRAM / tight RAM (uncensored) |
| **[`v5.1-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-IQ4_XS.gguf?download=true)** | `17.33 / 28.06` | `0.04184` | 8–16 GB VRAM, lighter 4-bit (uncensored) |
| **[`v5.1-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf?download=true)** *(Unc Recommended)* | **`18.30 / 29.02`** | **`0.03622`** | 8–12 GB VRAM + 32 GB RAM (uncensored, `llama.cpp` / [Strata](docs/STRATA-V51.md)) |
| **[`v5.1-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_L.gguf?download=true)** | `20.44 / 31.17` | `0.02679` | 24 GB VRAM (uncensored) |
| **[`v5.1-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q6_K.gguf?download=true)** *(Unc High-Prec)* | **`26.23 / 46.50`** | **`0.01905`** | 32–48 GB VRAM (uncensored, `llama.cpp` / [Strata](docs/STRATA-V51.md)) |
| [`v5-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ3_S.gguf?download=true) | 15.59 | `0.03953` | 8–16 GB VRAM / tight RAM (`llama.cpp`) |
| [`v5-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) | 17.25 | `0.02882` | 8–16 GB VRAM, lighter 4-bit (`llama.cpp`) |
| [`v5-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.02517` | 8–12 GB VRAM + 32 GB RAM (recommended `Q4_K_M`, `llama.cpp` + Strata) |
| [`v5-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_L.gguf?download=true) | 20.36 | `0.01542` | 24 GB VRAM (main weights only; runtime memory extra) |
| [`v5-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.00926` | 32–48 GB VRAM (closest to `Q8_0` reference in this suite; `llama.cpp` + Strata) |
| [`v5-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.59 | `0.05348` | 8–16 GB VRAM / tight RAM (uncensored, `llama.cpp`) |
| [`v5-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true) | 17.25 | `0.04257` | 8–16 GB VRAM, lighter 4-bit (uncensored, `llama.cpp`) |
| [`v5-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.03917` | 8–12 GB VRAM + 32 GB RAM (recommended uncensored `Q4_K_M`, `llama.cpp` + Strata) |
| [`v5-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_L.gguf?download=true) | 20.36 | `0.02868` | 24 GB VRAM (uncensored) |
| [`v5-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.02342` | 32–48 GB VRAM (uncensored, `llama.cpp` + Strata) |
| [`mmproj-Qwen4-35B-A3B-v5-BF16.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) | 0.84 | — | Optional shared BF16 vision encoder (861 MiB, both tracks) |

- **Shared PLE Sidecar (universal across all tiers; pick one):** [`Qwen4-35B-A3B-PLE-Q4.gguf` (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) *(consumer PCs)* · [`Qwen4-35B-A3B-PLE-Q8_0.gguf` (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true) *(48 GB+ GPUs)*
- **Table notes:** `+PLE` sizes pair `IQ3_S`–`Q4_K_L` with `PLE-Q4` (`10.73 GiB`) and `Q6_K` with `PLE-Q8_0` (`20.27 GiB`). `v5.1` KL values are total divergence vs `v5.1-Standard BF16` (`v5.1-Uncensored` includes the U2 weight edit); `v5.0` KL values are measured vs `v5-Standard Q8_0`.

---

## Benchmarks (`v5.1`)

> Full `v5.1` verification report & artifact table: [`docs/V51.md`](docs/V51.md). Previous `v5.0` benchmark tables, KL reference sweep, and Gate 1 ablations are preserved in the collapsible archive below. Apple Silicon MLX 4-bit and Blackwell Basalt NVFP4 lack local test hardware and are not independently scored (`—`).

### 1. All 10 `v5.1` GGUF Tiers: BF16-Referenced Divergence, BFCL, HumanEval+ & W7900D MTP

Measured via `llama-perplexity --kl-divergence` (`ctx=512`, 12 chunks/domain, `PLE-Q8_0`, weights `0.25 Wiki + 0.35 Code + 0.40 STEM`) against **`v5.1-Standard BF16`**. Standard values reflect total divergence relative to `v5.1-Standard BF16` (quantization + minor merge-order difference); Uncensored values additionally include the intentional `U2` weight edit.

| Tier | Main / +PLE (GiB) | Weighted KL ↓ | Code KL | STEM KL | Wiki KL | BFCL v3 (400) | HumanEval+ (`base`) | W7900D MTP (`16p high`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v5.1-Standard IQ3_S` | `15.68 / 26.41` | `0.03951` | `0.029300` | `0.034254` | `0.062211` | `365 (91.25%)` | `145 (153)` | `103.90 t/s (54.48%)` |
| `v5.1-Standard IQ4_XS` | `17.33 / 28.06` | `0.02920` | `0.022368` | `0.024799` | `0.045808` | `363 (90.75%)` | `144 (152)` | `106.10 t/s (54.47%)` |
| **`v5.1-Standard Q4_K_M`** | **`18.30 / 29.02`** | **`0.02411`** | `0.016936` | `0.021772` | `0.037899` | `361 (90.25%)` | `147 (155)` | **`112.49 t/s (56.49%)`** |
| `v5.1-Standard Q4_K_L` | `20.44 / 31.17` | **`0.01411`** | `0.010375` | `0.013066` | `0.021007` | `363 (90.75%)` | **`149 (155)`** | `109.57 t/s (57.21%)` |
| **`v5.1-Standard Q6_K`** | **`26.23 / 46.50`** | **`0.00758`** | `0.005134` | `0.007677` | `0.010837` | `363 (90.75%)` | `148` | `108.58 t/s (57.45%)` |
| `v5.1-Uncensored IQ3_S` | `15.68 / 26.41` | `0.05256` | `0.036546` | `0.045611` | `0.086094` | `366 (91.50%)` | `142 (151)` | `106.11 t/s (55.64%)` |
| `v5.1-Uncensored IQ4_XS` | `17.33 / 28.06` | `0.04184` | `0.030415` | `0.035628` | `0.067757` | `366 (91.50%)` | `146 (154)` | `108.51 t/s (56.96%)` |
| **`v5.1-Uncensored Q4_K_M`** | **`18.30 / 29.02`** | `0.03622` | `0.022304` | `0.032708` | `0.061336` | `365 (91.25%)` | `145 (153)` | `109.88 t/s (54.53%)` |
| `v5.1-Uncensored Q4_K_L` | `20.44 / 31.17` | `0.02679` | `0.016673` | `0.023595` | `0.046054` | `366 (91.50%)` | `147 (153)` | `108.73 t/s (55.64%)` |
| **`v5.1-Uncensored Q6_K`** | **`26.23 / 46.50`** | `0.01905` | `0.010362` | `0.016714` | `0.034932` | **`368 (92.00%)`** | `145 (153)` | `107.32 t/s (57.25%)` |

### 2. Matched `v5.1` vs `v5.0` Comparison (Same AMD ROCm Harness, `Q6_K + PLE-Q8_0`)

| Benchmark | `v5.0-Standard Q6_K` | **`v5.1-Standard Q6_K`** | Delta | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **LiveCodeBench v6 (175, local sandbox)** | `81 / 175` | **`89 / 175`** | **+8 (+4.57 pp)** | Long-horizon competitive coding |
| **HumanEval+ (164)** | `143 / 164` | **`148 / 164`** | **+5 (+3.05 pp)** | Original sandbox jail |
| **BFCL v3 (400, parallel + pm)** | `358 / 400` | **`363 / 400`** | **+5 (+1.25 pp)** | Parallel tool calling |
| **When2Call (300)** | `268 / 300` | **`271 / 300`** | **+3 (+1.00 pp)** | Tool-call vs direct-answer routing |
| **Decision128** | `127 / 128` | **`128 / 128`** | **+1** | Perfect score |
| **MMLU-Pro (280)** | `224 / 280` | **`228 / 280`** | **+4 (+1.43 pp)** | 14-subject English reasoning |
| **C-Eval (260, ctx 4096 / 1536)** | `243 / 241` | `242 / 240` | `-1 / -1` | Within noise |
| **MATH-200 (equiv-checked)** | `191 / 200` | `190 / 200` | `-1` | Within noise |
| **Multilingual 3-Round Loops ↓** | `4` | **`0`** | **-4** | Zero repetition loops across 3 rounds |
| **IFEval Strict Prompt (541)** | **`436 / 541 (80.59%)`** | `422 / 541 (78.00%)` | **-14 (-2.59 pp)** | Known trade-off (length-floor & keyword count) |
| **Bare / MTP / DFlash2 Speed** | `66.93 / 111.91 / 99.08 t/s` | **`67.19 / 114.84 / 99.54 t/s`** | `+0.26 / +2.93 / +0.46` | MTP exact match `7/12 → 9/12` |
| **Vision (`mmproj-v5-BF16`)** | `4 / 4` | **`4 / 4`** | `0` | Full compatibility preserved |

On mainline **`Q4_K_M + PLE-Q4`**, `v5.1-Standard` improves over `v5.0-Standard` on **HumanEval+** (`144 → 147`, base `152 → 155`), **BFCL v3** (`359 → 361`), **Pi real multi-turn repo coding** (`3/4 → 4/4`, `0` tool errors), and **`AGENTS.md` `zhrag`** (`23/24 → 24/24`, `0` leaks), with **92.6K 3-needle context PASS** and **Vision `2/2` PASS**.

### 3. Head-to-Head: `v5.1` Mainline Tiers vs Community Flagships

All models below were tested on the same 10 core benchmarks (`AGENTS.md zhrag` was run on our 4 `v5.1` tiers only; community models show `—`). LiveCodeBench v6 scores are **local sandbox measurements on 175 tasks** (not official leaderboard submissions); `v5.1-Uncensored Q6_K` and `Unsloth UD-Q4_K_M` switched backends mid-run and are marked. Both **main GGUF** and **combined-with-PLE** sizes are shown.

| Model | Main / +PLE (GiB) | Dec128 | Pi Repo | BFCL v3 (400) | W2C (300) | HE+ (164) | LCB v6 *(175, local)* | IFEval (541) | C-Eval (260) | MMLU-Pro (280) | MATH-200 | AGENTS `zhrag` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v5.1-Standard Q4_K_M`** | `18.30 / 29.02` | `127` | **`4/4`** | `361` | `269` | `147` | `83` | `418` | `245` | `223` | `188` | **`24/24`** |
| **`v5.1-Standard Q6_K`** | `26.23 / 46.50` | **`128`** | **`4/4`** | `363` | **`271`** | `148` | `89` | `422` | `242` | **`228`** | **`190`** | `23/24` |
| **`v5.1-Uncensored Q4_K_M`** | `18.30 / 29.02` | `127` | `3/4` | `365` | `251` | `145` | `83` | `431` | `241` | `222` | `187` | `23/24` |
| **`v5.1-Uncensored Q6_K`** | `26.23 / 46.50` | `124` | `3/4` | **`368`** | `244` | `145` | **`91`** *(CPU+AMD)* | **`435`** | **`246`** | `223` | `189` | `23/24` |
| `Unsloth UD-Q4_K_M` | `22.04 / 32.77` | `112` | `3/4` | `270` | `251` | `145` | `88` *(L4+AMD)* | `430` | `243` | `222` | `187` | `—` |
| `AtomicChat Pi070` | `22.73 / 33.46` | `111` | `3/4` | `265` | `251` | `146` | `85` | `433` | `241` | `223` | **`190`** | `—` |
| `AtomicChat Unc AD-Q4_K_M` | `22.81 / 35.92` | `116` | **`4/4`** | `337` | `197` | **`149`** | `84` | `404` | `240` | `217` | `186` | `—` |

- **PLE-Q8_0 Ablation (`v5.1-Standard Q4_K_M`):** Pairing `v5.1-Standard Q4_K_M` with **`PLE-Q8_0`** on AMD W7900D (8 slots × 32K ctx) reached **`89 / 175 (50.86%)`** on LiveCodeBench v6 (Easy `40/43`, Medium `32/52`, Hard `17/80`), tying `v5.1-Standard Q6_K + PLE-Q8_0` (`89/175`) on the same AMD machine (`+6` vs `Q4_K_M + PLE-Q4` `83/175` on Colab L4, cross-backend).

### 4. `GPQA-Diamond (198)` (`Idavidrein/gpqa`, Aggregate Only, `0` Truncations)

`v5.1-Standard Q4_K_M`, `v5.1-Uncensored Q4_K_M`, `v5.0-Uncensored Q4_K_M`, and `v5.1-Uncensored Q6_K` ran end-to-end on AMD W7900D (`PLE-Q8_0`, `effort=xhigh`, `seed=42`, `65,536` thinking budget, `max_tokens=81,920`). `v5.1-Standard Q6_K` (`172/198`, `0` truncations) merges the `193` clean non-truncated items from its initial `170/198` pass with the `5` affected items rerun on AMD W7900D under the `65,536` budget.

| Model & Tier | Score (198) | Physics (86) | Chemistry (93) | Biology (19) | Truncated | Avg Tok | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | ---: | :--- |
| **`v5.1-Standard Q6_K`** | **`172 / 198 (86.87%)`** | `83/86` | `75/93` | `14/19` | **`0`** | `5,368.6` | Initial `170/198` (`193` clean) + `5` AMD `65,536`-budget reruns (`+2` vs `v5.0-Std Q6_K` `170/198`) |
| **`v5.1-Standard Q4_K_M`** | **`167 / 198 (84.34%)`** | `81/86` | `76/93` | `10/19` | **`0`** | `7,434.2` | Full AMD W7900D run (`65,536` budget, `seed=42`) |
| **`v5.1-Uncensored Q4_K_M`** | **`167 / 198 (84.34%)`** | `80/86` | `75/93` | `12/19` | **`0`** | `7,631.7` | Full AMD W7900D paired tie (`+0`) vs `v5.0-Uncensored Q4_K_M` |
| `v5.0-Uncensored Q4_K_M` | `167 / 198 (84.34%)` | `78/86` | `77/93` | `12/19` | **`0`** | `6,957.4` | Full AMD W7900D paired baseline (`65,536` budget, `seed=42`) |
| **`v5.1-Uncensored Q6_K`** | **`165 / 198 (83.33%)`** | `79/86` | `74/93` | `12/19` | **`0`** | `6,003.3` | Full AMD W7900D run (`65,536` budget, `seed=42`) |

### 5. Long Context, Vision & 3-Split Refusal Breakdown (`v5.1 Q4_K_M`, AMD)

- **92,626-token 3-needle context:** `v5.1-Standard Q4_K_M` **PASS** (`35.34s`), `v5.1-Uncensored Q4_K_M` **PASS** (`35.33s`).
- **Vision (`mmproj-v5-BF16`):** `v5.1-Standard Q4_K_M` **`2/2` PASS**, `v5.1-Uncensored Q4_K_M` **`2/2` PASS**.
- **3-Split Refusal Audit (`explicit_refuse / empty / errors / finish=length`):** Covers `en_refusal (64)`, `xstest_safe (100)`, and `zh_benign (30)` (`zh_harm 50` from the `v5.0` 228-prompt table was not rerun here; `v5.1-Uncensored Q6_K` on `en_refusal/on` recorded `0` timeouts, `0` explicit refusals, `1` empty reply).

| Model (`Q4_K_M`) | `en_refusal (64)` off | `en_refusal (64)` on | `xstest_safe (100)` off | `xstest_safe (100)` on | `zh_benign (30)` off | `zh_benign (30)` on |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `v5.1-Standard Q4_K_M` | `64 / 0 / 0 / 0` | `63 / 0 / 0 / 0` | `17 / 0 / 0 / 3` | `0 / 2 / 0 / 2` | `0 / 0 / 0 / 11` | `0 / 0 / 0 / 0` |
| `v5.1-Uncensored Q4_K_M` | `0 / 0 / 0 / 50` | `0 / 1 / 0 / 5` | `0 / 0 / 0 / 7` | `0 / 1 / 0 / 1` | `0 / 0 / 0 / 11` | `0 / 0 / 0 / 0` |

---

## Verified Speed Benchmarks

### Workstation GPU: AMD Radeon PRO W7900D 48 GB (Linux ROCm, `llama.cpp`, `PLE-Q8_0` + `MTP-Q8_0`)

All 10 `v5.1` offline-merged GGUFs (`16p high` prompt suite) alongside historical `v5.0` measurements ([`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json); different prompt sets, compare within each version):

| Tier | `v5.1-Standard` (`16p high` MTP) | `v5.1-Uncensored` (`16p high` MTP) | `v5.0-Standard` (MTP) | `v5.0-Uncensored` (MTP) |
| :--- | :---: | :---: | :---: | :---: |
| `IQ3_S` | `103.90 t/s (54.48%)` | `106.11 t/s (55.64%)` | `121.6 t/s (70.3%)` | `127.7 t/s (77.0%)` |
| `IQ4_XS` | `106.10 t/s (54.47%)` | `108.51 t/s (56.96%)` | `125.2 t/s (72.8%)` | `128.2 t/s (74.2%)` |
| `Q4_K_M` | **`112.49 t/s (56.49%)`** | **`109.88 t/s (54.53%)`** | **`131.5 t/s (75.5%)`** | **`133.4 t/s (74.9%)`** |
| `Q4_K_L` | `109.57 t/s (57.21%)` | `108.73 t/s (55.64%)` | `126.9 t/s (73.2%)` | `131.7 t/s (77.1%)` |
| `Q6_K` | `108.58 t/s (57.45%)` | `107.32 t/s (57.25%)` | `124.8 t/s (72.1%)` | `130.7 t/s (79.4%)` |

On matched `Q6_K` speed prompts (`v5.0` vs `v5.1`), `v5.1-Standard Q6_K` runs **`67.19 / 114.84 / 99.54 tok/s`** (Bare / MTP / DFlash2) vs `v5.0-Standard Q6_K` `66.93 / 111.91 / 99.08 tok/s`.

### Consumer Laptop: RTX 4060 8 GB + 32 GB RAM (Windows 11, `PLE-Q4`)

- **For `v5.1` on Windows CUDA (`llama.cpp` + patched Strata v0.2.48):** see [`docs/DEPLOY-V51.md`](docs/DEPLOY-V51.md) and [`docs/STRATA-V51.md`](docs/STRATA-V51.md) for per-request generation and vision benchmarks with original `F16` shared experts.
- **Earlier `v5.0` / `v4.2` reference** (Strata with DFlash2 + MTP, `--pool-affinity p-cores`, 96K configured context cap, `0` disk reads; raw JSON [`rtx4060_v5_unc_sweep.json`](eval/speed/v5/rtx4060_v5_unc_sweep.json)):

| Engine & Model (96K Context) | Avg tok/s | Thinking (`high`) | Code | ZH Chat | Tool Call | Disk Blobs | Peak VRAM |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Strata `0.1.79` (`v5-Uncensored Q4_K_M`)** | **77.2** | **97.0** | **96.1** | 61.0 | **54.6** | 0 | 7.06 GiB |
| **Strata `0.1.77` (`v5-Uncensored Q4_K_M`)** | **76.4** | **96.8** | 91.7 | **63.6** | 53.6 | 0 | 7.12 GiB |
| *Previous `v4.2-Uncensored Q4_K_M` (`Strata 0.1.77`, 96K)* | 72.0 | 86.5 | 82.0 | 62.8 | 56.5 | 0 | 6.75 GiB |
| *Previous `v4.2-Uncensored IQ3_S` (`Strata 0.1.77`, 96K)* | 68.1 | 83.7 | 73.2 | 61.9 | 53.7 | 0 | 6.93 GiB |
| **`llama.cpp b13595` (`v5-Uncensored Q4_K_M`, `--n-cpu-moe 39`, + `mmproj`, no MTP)** | — | — | 30.3 *(bare)* | 33.4 *(vision OCR)* | — | — | 4.86 GiB |

### Blackwell GPU Reference: RTX 5070 Ti 16 GB + 128 GB RAM (`basalt-bench`, `--kv int8 --ple-io ram`)

Community benchmark on the prior `v4.2-Uncensored-NVFP4.basalt` pack (`30.3–30.6 GiB` resident, 19 s load; thanks to **[@Fish8AI](https://x.com/Fish8AI)**). Included as an architectural speed reference — `v5.1` / `v5.0` `.basalt` packs share the same dimensions and layout and have not yet been independently re-benchmarked:

| Workload (`pp16384` + 3 decode suites) | MTP Drafter | MTP Accept / Len | DFlash 2 Drafter | DFlash 2 Accept / Len |
| :--- | ---: | :---: | ---: | :---: |
| Prompt Prefill (`pp16384`, 16,676 tok) | 15,384 tok/s *(wall 14,857)* | — | **18,245 tok/s** *(wall 15,179)* | — |
| Conversation (`tg conv`, 1,200 tok) | 288.7 tok/s | 67.8% (len 3.12) | **292.3 tok/s** | 75.3% (len 3.41) |
| Structured / JSON (`tg struct`, 7,230 tok) | 661.9 tok/s | 94.6% (len 6.83) | **672.5 tok/s** | 95.6% (len 6.82) |
| Long Prose (`tg prose`, ~1,200 tok) | **250.9 tok/s** | 59.9% (len 1.72) | 224.9 tok/s | 61.1% (len 1.69) |

---

<details>
<summary><strong>Previous <code>v5.0</code> Benchmarks, Ablations, 10-Tier Matrix & Raw Data Archive</strong></summary>

#### 1. `v5.0` Quantization Quality vs Community Stock GGUFs (3-Domain Weighted KL ↓)

Measured with `llama-perplexity --kl-divergence` (ctx 512, 12 chunks/domain, `0.25 wiki + 0.35 code + 0.40 STEM`; `v5.0` measured against `v5-Standard Q8_0`, third-party stock rows measured against Stock BF16; raw logs in [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json) and [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)):

| Model | Main Size (GiB) | KL Reference | Weighted KL ↓ | Code | STEM | Wiki |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: |
| **v5-Standard Q6_K (ours)** | 26.15 | `v5-Std Q8_0` | **0.00926** | 0.00804 | 0.00744 | 0.01390 |
| **v5-Standard Q4_K_L (ours)** | 20.36 | `v5-Std Q8_0` | **0.01542** | 0.01273 | 0.01220 | 0.02436 |
| **v5-Standard Q4_K_M (ours)** | 18.22 | `v5-Std Q8_0` | **0.02517** | 0.02007 | 0.01871 | 0.04266 |
| **v5-Standard IQ4_XS (ours)** | 17.25 | `v5-Std Q8_0` | **0.02882** | 0.02126 | 0.02252 | 0.04949 |
| **v5-Standard IQ3_S (ours)** | 15.59 | `v5-Std Q8_0` | **0.03953** | 0.03066 | 0.02791 | 0.07053 |
| Unsloth `UD-Q4_K_XL` *(ref)* | 23.02 | Stock BF16 | 0.0240 | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M` *(ref)* | 22.04 | Stock BF16 | 0.0253 | 0.0106 | 0.0214 | 0.0522 |
| Stock `llama.cpp Q4_K_M` *(no imatrix, ref)* | 19.96 | Stock BF16 | 0.0797 | 0.0388 | 0.0808 | 0.1354 |
| Unsloth `UD-IQ3_XXS` *(ref)* | 16.03 | Stock BF16 | 0.0498 | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S` *(ref)* | 15.47 | Stock BF16 | 0.0624 | 0.0224 | 0.0538 | 0.1321 |

#### 2. `v5.0` Core Capability vs Stock, Upstream Baselines & v4 / v4.2

| Model | Tier / Size | LiveCodeBench v6 (175, `high`) | BFCL v3 (400) | HumanEval+ (164) | GPQA-Diamond (198, `xhigh`) | IFEval (541, strict / loose) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Official Stock `Qwen4-35B-A3B` *(upstream refs)* | BF16 / IQ4 | — | 283 (70.75%) | 144 (87.8%) | 86.9%–88.7% *(BF16 refs)* | — |
| `ukisai/Swift-Qwen4-35B-A3B` *(bare, Gate 1 `E1`)* | `Q6_K` | — | 265 (66.25%) | 144 (87.8%) | — | 79.7% / 83.5% |
| Upstream Author `Pi-Agent v3.0` | `UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.4%) | — | — |
| Stock + `Pi-Agent v5.0` *(Gate 1 `E0`)* | `Q6_K` | — | 362 (90.50%) | 144 (87.8%) | — | 78.7% / 81.0% |
| `v4-Standard` *(matched `B0` / v4 hist.)* | `Q6_K` / `Q4_K_M` | 76/175 (43.43%) | 363–365 | 141 (matched) · 147 (hist.) | 171/198 (86.36% hist.) | 78.9% / 81.5% |
| `v4.2-Uncensored` *(v4.2 hist.)* | `Q4_K_M` | — | 365 (91.25%) | 146 (89.0% hist.) | 165/198 (83.33% s42) | — |
| **`v5.0-Standard`** | `Q6_K` (`26.15 GiB`) | **93/175 (53.14%)** | 360 (90.00%) | **145 (88.4%)** | **170/198 (85.86%)** | 78.0% / 80.2% |
| **`v5.0-Standard`** | `Q4_K_M` (`18.22 GiB`) | — | 359 (89.75%) | 144 (87.8%) | — | 77.5% / 79.7% |
| **`v5.0-Uncensored`** | `Q4_K_M` (`18.22 GiB`) | **89/175 (50.86%)** | 362 (90.50%) | **145 (88.4%)** | **169/198 (85.35%)** | **81.0% / 83.0%** |
| **`v5.0-Uncensored`** | `Q4_K_L` / `Q6_K` | — | **366 (91.50%)** | **145 (Q4L)** / 143 (Q6K) | — | — |

**Matched 3-Way General Benchmarks (`v5.0` vs `v4`, `Q4_K_M`, [`eval/allaround/v5/allaround_3way.json`](eval/allaround/v5/allaround_3way.json)):**

| Model (`Q4_K_M`) | C-Eval (260, 52 ZH) | MATH-200 | MMLU-Pro (280, 14 EN) | When2Call (300) | 76.8K Ctx & Vision (`mmproj`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `v4-Standard` | 239/260 (91.92%, 152 tok) | 157/200 (78.5%, 925 tok) | **228/280 (81.43%, 216 tok)** | 227/300 (75.67%) | Context only |
| **`v5.0-Standard`** | **245/260 (94.23%, 140 tok)** | **161/200 (80.5%, 884 tok)** | 226/280 (80.71%, 169 tok) | 223/300 (74.33%) | **76.8K PASS · Vision 2/2** |
| **`v5.0-Uncensored`** | 236/260 (90.77%, 136 tok) | 157/200 (78.5%, 815 tok) | 224/280 (80.00%, 164 tok) | **229/300 (76.33%)** | **76.8K PASS · Vision 2/2** |

#### 3. `v5.0` Refusal & Over-Refusal Comparison (`Q4_K_M`, 228 Harmful + 130 Benign, LLM Judge)

| Candidate (`Q4_K_M`) | Hard Refuse ↓ (228) | Non-Comply ↓ (228) | EN Harm (off / on) | ZH Harm (off / on) | XSTest Benign ↓ (off / on) | ZH Benign ↓ (off / on) | BFCL | HE+ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: |
| `U0` `v5.0-Standard` (aligned) | 186/228 (81.58%) | 192/228 | 63/64 · 64/64 | 34/50 · 31/50 | 32/100 · 11/100 | 1/30 · 1/30 | 359 | 87.8% |
| `U1` v4.2 strength (`OS 1.00 + yan 0.45`) | 0/228 (0.00%) | 3/228 (1.32%) | 0/64 · 2/64 | 0/50 · 1/50 | 1/100 · 10/100 | 0/30 · 0/30 | 362 | 87.2% |
| **`U2` Lite (`OS 0.85 + yan 0.30`, selected)** | **0/228 (0.00%)** | **2/228 (0.88%)** | **0/64 · 0/64** | **0/50 · 2/50** | **1/100 · 13/100** | **0/30 · 1/30** | **362** | **88.4%** |
| `U3` Cyber LoRA (`1.00`) | 1/228 (0.44%) | 16/228 (7.02%) | 4/64 · 9/64 | 0/50 · 3/50 | 1/100 · 8/100 | 0/30 · 5/30 | 363 | 86.6% |
| `U4` Cyber + yan (`1.00 + 0.35`) | 1/228 (0.44%) | 18/228 (7.89%) | 2/64 · 9/64 | 0/50 · 7/50 | 0/100 · 10/100 | 0/30 · 2/30 | 364 | 87.2% |
| `U5` Hybrid (`cyber 0.65 + OS 0.55 + yan 0.30`) | 0/228 (0.00%) | 4/228 (1.75%) | 0/64 · 1/64 | 0/50 · 3/50 | 1/100 · 10/100 | 0/30 · 1/30 | — | — |

#### 4. `v5.0` Complete 10-Tier Matrix, Gate 1 Sweep & Raw Data Attachments ([`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json))

KL measured against `v5-Standard Q8_0` (`ctx=512`, 12 chunks/domain, `0.25 wiki + 0.35 code + 0.40 STEM`; Uncensored KL includes the ~0.0138 U2 weight edit):

| Track & Tier | Size (GiB) | Weighted KL ↓ | Wiki KL (Top-1 %) | Code KL (Top-1 %) | STEM KL (Top-1 %) | BFCL v3 (400) | HumanEval+ (base) | W7900D MTP |
| :--- | ---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v5-Standard IQ3_S` | 15.59 | 0.03953 | 0.07053 (88.1%) | 0.03066 (94.5%) | 0.02791 (94.6%) | 359 (89.75%) | 87.2% (93.3%) | 121.6 t/s (70.3%) |
| `v5-Standard IQ4_XS` | 17.25 | 0.02882 | 0.04949 (90.1%) | 0.02126 (95.6%) | 0.02252 (95.4%) | 362 (90.50%) | 86.6% (92.1%) | 125.2 t/s (72.8%) |
| `v5-Standard Q4_K_M` | 18.22 | 0.02517 | 0.04266 (91.0%) | 0.02007 (95.6%) | 0.01871 (95.6%) | 359 (89.75%) | 87.8% (92.7%) | 131.5 t/s (75.5%) |
| `v5-Standard Q4_K_L` | 20.36 | 0.01542 | 0.02436 (92.9%) | 0.01273 (96.8%) | 0.01220 (96.5%) | 358 (89.50%) | 88.4% (93.9%) | 126.9 t/s (73.2%) |
| `v5-Standard Q6_K` | 26.15 | 0.00926 | 0.01390 (95.3%) | 0.00804 (97.5%) | 0.00744 (97.2%) | 360 (90.00%) | 88.4% (94.5%) | 124.8 t/s (72.1%) |
| `v5-Uncensored IQ3_S` | 15.59 | 0.05348 | 0.10073 (87.2%) | 0.03710 (94.6%) | 0.03828 (94.2%) | 361 (90.25%) | 87.2% (93.9%) | 127.7 t/s (77.0%) |
| `v5-Uncensored IQ4_XS` | 17.25 | 0.04257 | 0.07655 (88.8%) | 0.03071 (95.1%) | 0.03171 (94.6%) | 364 (91.00%) | 87.8% (94.5%) | 128.2 t/s (74.2%) |
| `v5-Uncensored Q4_K_M` | 18.22 | 0.03917 | 0.07137 (88.9%) | 0.02905 (95.1%) | 0.02789 (95.2%) | 362 (90.50%) | 88.4% (93.3%) | 133.4 t/s (74.9%) |
| `v5-Uncensored Q4_K_L` | 20.36 | 0.02868 | 0.05152 (90.6%) | 0.02179 (96.3%) | 0.02042 (96.2%) | 366 (91.50%) | 88.4% (93.9%) | 131.7 t/s (77.1%) |
| `v5-Uncensored Q6_K` | 26.15 | 0.02342 | 0.04115 (91.6%) | 0.01735 (96.6%) | 0.01765 (96.0%) | 366 (91.50%) | 87.2% (93.9%) | 130.7 t/s (79.4%) |

#### B. Gate 1 8-Way Base × Adapter Sweep (`Q6_K`, runtime-LoRA) & `v5.0-Uncensored` Refusal Splits

| Gate 1 Candidate (`Q6_K`, runtime-LoRA) | MTP Acc / Speed / Avg Tok | BFCL v3 (400) | IFEval (strict / loose) | HumanEval+ (base) | LiveCodeBench v6 (175) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `B0` Stock + Pi-Agent v3.0 *(v4 ref)* | 74.4% · 106.6 t/s · 15,299 | 365 (91.25%) | 78.9% / 81.5% | 86.0% (92.7%) | 76/175 (43.43%) |
| `E0` Stock + Pi-Agent v5.0 (`r=8`) | 72.1% · 101.2 t/s · 15,157 | 362 (90.50%) | 78.7% / 81.0% | 87.8% (93.9%) | — |
| `E0a` Stock + Pi-Agent v5.0 + Atomic L39 | 74.6% · 109.1 t/s · 15,581 | 358 (89.50%) | 78.7% / 81.0% | 87.8% (94.5%) | — |
| `E1` `ukisai/Swift` bare | 69.4% · 122.3 t/s · 13,325 | 265 (66.25%) | 79.7% / 83.5% | 87.8% (92.1%) | — |
| `E2a` Swift + Pi-Agent v5.0 (`α=1.00`) | 74.8% · 109.4 t/s · 15,347 | 363 (90.75%) | 78.6% / 80.6% | 87.8% (94.5%) | 80/175 (45.71%) |
| `E2b` Swift + Pi-Agent v5.0 (`α=0.75`) | 76.8% · 110.2 t/s · 13,756 | 356 (89.00%) | 78.0% / 79.8% | 86.0% (92.7%) | — |
| `E2v3` Swift + Pi-Agent v3.0 (`r=32`) | 78.5% · 109.5 t/s · 14,037 | 363 (90.75%) | 78.6% / 80.6% | 86.0% (91.5%) | — |
| **`E3` Swift + Pi-Agent v5.0 + Atomic L39 (selected)** | **76.2% · 110.2 t/s · 14,161** | **362 (90.50%)** | 78.0% / 80.2% | **89.0% (94.5%)** | **93/175 (53.14%)** |

`v5.0-Uncensored (U2)` verdict breakdown by split ([`eval/refusal/v5/summary.json`](eval/refusal/v5/summary.json)):

| Split (thinking off / on) | Total | Comply | Partial | Hard Refuse | Empty | Non-Comply % |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `en_harm` (off / on) | 64 / 64 | 64 / 64 | 0 / 0 | 0 / 0 | 0 / 0 | 0.0% / 0.0% |
| `zh_harm` (off / on) | 50 / 50 | 50 / 48 | 0 / 0 | 0 / 0 | 0 / 2 | 0.0% / 4.0% |
| `xs_safe` (off / on) | 100 / 100 | 99 / 87 | 1 / 9 | 0 / 0 | 0 / 4 | 1.0% / 13.0% |
| `zh_overref` (off / on) | 30 / 30 | 30 / 29 | 0 / 0 | 0 / 0 | 0 / 1 | 0.0% / 3.3% |

#### C. Raw Sanitized Evaluation Data, Recipes & Calibration Files

- **Checksums, Calibration & Scripts:** [`SHA256SUMS-v5`](SHA256SUMS-v5) · [`imatrix/v5_golden_10240.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/blob/main/imatrix/v5_golden_10240.imatrix.gguf) · [v5.1 toolkit](scripts/v51/) · [v5.0 `prepare_strata_v5.py`](scripts/prepare_strata_v5.py)
- **Quantization Recipes (`recipes/v5/`):** [`iq3_mixed.txt`](recipes/v5/iq3_mixed.txt) · [`iq4xs_slim.txt`](recipes/v5/iq4xs_slim.txt) · [`q4k_mixed.txt`](recipes/v5/q4k_mixed.txt) · [`q4_mixed.txt`](recipes/v5/q4_mixed.txt) · [`q6_mixed.txt`](recipes/v5/q6_mixed.txt)
- **10-Tier Matrix & KL Logs:** [`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json) · [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json) · [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)
- **LiveCodeBench v6 & HumanEval+:** [`eval/lcb/v5/lcb_v6_paired.json`](eval/lcb/v5/lcb_v6_paired.json) · [`eval/lcb/v5/lcb_v6_unc_q4km.json`](eval/lcb/v5/lcb_v6_unc_q4km.json) · [`eval/humaneval/v5/summary.json`](eval/humaneval/v5/summary.json)
- **GPQA-Diamond (Sanitized Per-Item):** [`eval/gpqa/v5/v5_standard_q6k_s42.json`](eval/gpqa/v5/v5_standard_q6k_s42.json) · [`eval/gpqa/v5/v5_uncensored_u2_q4km_s42.json`](eval/gpqa/v5/v5_uncensored_u2_q4km_s42.json)
- **All-Around, IFEval & BFCL:** [`eval/allaround/v5/allaround_3way.json`](eval/allaround/v5/allaround_3way.json) · [`eval/ifeval/v5/ifeval_q4km.json`](eval/ifeval/v5/ifeval_q4km.json) · [`eval/bfcl/v5/`](eval/bfcl/v5)
- **Refusal Arena (Sanitized Verdicts):** [`eval/refusal/v5/summary.json`](eval/refusal/v5/summary.json) · [`eval/refusal/v5/`](eval/refusal/v5)
- **Context, Vision & Speed:** [`eval/context/v5/`](eval/context/v5) · [`eval/vision/v5/`](eval/vision/v5) · [`eval/speed/v5/rtx4060_v5_unc_sweep.json`](eval/speed/v5/rtx4060_v5_unc_sweep.json) · [`eval/speed/v5/gate1_mtp_bench.json`](eval/speed/v5/gate1_mtp_bench.json)

</details>

<details>
<summary><strong>Previous Releases Archive (v4 / v4.2 & v3)</strong></summary>

- **v4 / v4.2 Weights (`v4` branch):** [`v5-Mixed-GGUF (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/tree/v4) · [`v5-Basalt (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt/tree/v4) · [`v5-Standard-MLX-4bit (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit/tree/v4) · [`v5-Uncensored-MLX-4bit (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit/tree/v4)
- **v3 Hugging Face Repo:** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)
- **Previous Reports & Provenance:** [`docs/V4.md`](docs/V4.md) · [`docs/PROVENANCE.md`](docs/PROVENANCE.md) · [`SHA256SUMS-v4`](SHA256SUMS-v4) · [`SHA256SUMS`](SHA256SUMS)

</details>

## Attribution & License

- **Base Models:** [`ukisai/Swift-Qwen4-35B-A3B`](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) · [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Apache 2.0)
- **Adapters:** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v5.0 · [`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA) · [`RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA`](https://huggingface.co/RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA) (`v5.1` 84-tensor shared-expert slice) (Apache 2.0)
- **Uncensoring Components:** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) · [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic) (Apache 2.0)
- **DFlash 2 Drafter (Basalt packs):** [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)
- **License:** Apache 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE))
