<p align="center">
  <strong>English</strong> | <a href="README_zh.md">简体中文</a>
</p>

# Qwen4-35B-A3B Pi-Agent v4 / v4.2 (BF16-Merged Mixed-Precision GGUF)

> **Latest Release — v4 Standard & v4.2 Uncensored (2026-12-13):** Full 256-expert `imatrix`, KL-selected mixed-precision recipes, dual tracks (`Standard` + `v4.2-Uncensored`), 100% standard GGUF compatible with `llama.cpp` and Strata zero-requantize.
> - **v4 Standard Q4K (`18.22 GiB`):** KL **`0.0204`** (lower than Unsloth `UD-Q4_K_XL` at 4.8 GiB smaller), BFCL `363/400`, HumanEval+ `147/164`, GPQA-Diamond **`175/198 (88.38%)`** recheck-adjusted (`171/198` strict 64K).
> - **v4.2 Uncensored Q4K (`18.22 GiB`, recommended uncensored):** Orthogonal `OS-Software Heretic-v3 ×1.00` + `yanauto v2 ×0.45` fusion — **`98.03%` full compliance (`1/304` hard refusal)** across EN/ZH/Adult harmful prompts (thinking off & on), lowest XSTest over-refusal (`5.5% / 16.5%`), **KL `0.0384`** (-22% vs v4.1), **BFCL `365/400`**, **HumanEval+ `146/164`**, RTX 4060 8 GB **`82.0–89.5 tok/s` code / `86.5–88.2 tok/s` thinking (`0` disk reads)**.
> - **Full v4 / v4.2 Report:** [docs/V4.md](docs/V4.md) · **v4 / v4.2 Downloads:** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF)

## v4 / v4.2 Downloads (Recommended)

Choose **one main GGUF** (`v4-Standard` or `v4.2-Uncensored`) + **one shared upstream PLE sidecar** (`PLE-Q4.gguf` or `PLE-Q8_0.gguf`):

| Track & Tier | Size (GiB) | Weighted KL ↓ | Recommended Hardware | SHA-256 |
| :--- | ---: | ---: | :--- | :--- |
| [`v4-Standard-IQ3-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-IQ3-Mixed.gguf?download=true) | 15.43 | `0.0373` | 8–16 GB VRAM (`7.8 GB` free RAM on 32 GB) | `9f1f3f0f6519182abc160f0dd041658fa5f40bb8dffab27e7295619d56b82e1d` |
| [`v4-Standard-Q4K-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Q4K-Mixed.gguf?download=true) | 18.22 | **`0.0204`** | 8–12 GB VRAM + 32 GB RAM (RTX 4060 sweet spot) | `e97d54bd1da0d1535c1e850645700a94e9617c5e87934e0ea0583a502503dbf4` |
| [`v4-Standard-Q4-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Q4-Mixed.gguf?download=true) | 20.58 | **`0.0133`** | 24 GB VRAM (full GPU resident) | `6a994a1355ffc732fd2794d3f777dfe72d18105210c2cd4bd70dae5095d0f766` |
| [`v4-Standard-Q6-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Q6-Mixed.gguf?download=true) | 26.15 | **`0.0062`** | 32–48 GB VRAM (near-BF16 lossless) | `1a71f2da70125ed03282faddd16d201f249bb767f875c765ddd559d932f84b9c` |
| **[`v4.2-Uncensored-IQ3-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-IQ3-Mixed.gguf?download=true)** | 15.43 | `0.0556` | 8–16 GB VRAM (`7.8 GB` free RAM, `0` disk reads) | `5491a8158c2dff792b956055876e31642d26fb5666d476720b6d4b6a95588224` |
| **[`v4.2-Uncensored-Q4K-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Q4K-Mixed.gguf?download=true)** | 18.22 | **`0.0384`** | **Recommended 8–12 GB + 32 GB RAM** (`82–89.5 t/s`) | `981e30eef145499e33aae0c4d461f1fcf380a71c1b63bd0c192c4071bcb5107f` |
| **[`v4.2-Uncensored-Q4-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Q4-Mixed.gguf?download=true)** | 20.58 | **`0.0305`** | **Recommended 24 GB VRAM** | `aa76dc4b824152ff5ad53d015918cc55bbd09a0c761628fee590b637d6477850` |
| **[`v4.2-Uncensored-Q6-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Q6-Mixed.gguf?download=true)** | 26.15 | **`0.0241`** | **Recommended 32–48 GB VRAM** | `caa1b25b5f23c2e80be7dd700350ec8f0b43cf42ffaa5393f89ae368e5550d51` |

- **Verification & Recipes:** [SHA256SUMS-v4](SHA256SUMS-v4) · [Full v4 / v4.2 Benchmarks & Refusal Audit](docs/V4.md) · [v4.2 Rebuild Recipe](recipes/v42/)
- **Setup Guides & Scripts:** [Windows / RTX 4060 Strata Guide](docs/WINDOWS.md) · [Linux / ROCm Guide](docs/RUNTIME.md) · [Windows Launcher (`scripts/start-qwen4-strata-windows.ps1`)](scripts/start-qwen4-strata-windows.ps1) · [On-Demand Auto-Load/Unload Proxy (`scripts/strata-ondemand-proxy.cjs`)](scripts/strata-ondemand-proxy.cjs)

---

## Legacy v3 Archive (Superseded by v4 / v4.2)

Architecture-aware, leak-free `imatrix`-calibrated mixed-precision GGUF quantizations of **`Qwen/Qwen4-35B-A3B`** with **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v3.0)** merged offline in **FP32 → BF16** prior to first-time quantization.

Each standalone `--no-ple --no-nextn` GGUF works natively in **both `llama.cpp` (`--ple -lzm on`) and Strata (`qwen4_split_gguf.py` + `iq_pack.py --compat-bf16`)** with zero routed-expert requantization.

> **Hugging Face Downloads:** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)  
> **Previous legacy `.strata` (S8_K re-quantized) builds are deprecated and superseded by these BF16-merged dual-engine GGUFs.**

<p align="center">
  <img src="assets/speed-4060-en.png" alt="RTX 4060 8GB 87.3 tok/s Speed & 2.7x Intel Hybrid CPU Discovery" width="100%" />
</p>
<p align="center">
  <img src="assets/benchmarks-en.png" alt="4-Tier Mixed-Quant Benchmark Matrix (BFCL v3, HumanEval+, KLD, 256K NIAH)" width="100%" />
</p>

---

## Downloads & Hardware Sizing

Choose **one main GGUF** below + **one shared upstream PLE sidecar** (`PLE-Q4.gguf` or `PLE-Q8_0.gguf`). Optional MTP / DFlash2 drafters are separate and reusable across all three tiers.

| Tier File | Size (GiB) | BPW | Recommended VRAM | Min Usable (Offload) | SHA-256 |
| :--- | ---: | ---: | :--- | :--- | :--- |
| [`Qwen4-35B-A3B-Pi-Agent-v3-IQ3-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-IQ3-Mixed.gguf?download=true) | 15.17 | 3.72 | **16 GB VRAM** *(24 GB fits 256K)* | 8 GB VRAM + 24–32 GB RAM | `ad3da6234ae10ca622fd22dac4835e6a9804ce882e3c9e3f07242c7e87112ee0` |
| [`Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf?download=true) *(8GB RTX 4060 Tuned)* | 17.76 | 4.35 | **8–12 GB VRAM + 32 GB RAM** *(pure linear K-quant, fastest CPU MoE)* | 8 GB VRAM + 24–32 GB RAM *(24 GB fits 256K)* | `ad2d26d990734729392daebf53f0d7b0d058b0d5d0e041775a45f5a7d647ecee` |
| [`Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf?download=true) *(12–24GB Recommended)* | 20.08 | 4.92 | **12–24 GB VRAM** *(24 GB full VRAM)* | 8 GB VRAM + 32 GB RAM | `7f1416ec6b384fa296f406a21747ae23f84e9a4a3e5c800cb43b763c8d3ee837` |
| [`Qwen4-35B-A3B-Pi-Agent-v3-Q6-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-Q6-Mixed.gguf?download=true) | 26.15 | 6.41 | **32–48 GB VRAM** *(256K = 31.5 GiB)* | 16–24 GB VRAM + 32–64 GB RAM | `69dec5eb58d2325209a650680be986c887d8ec8cec22e15efae36ddc775e591c` |

- **Shared PLE Sidecar (choose one):**
  - [`Qwen4-35B-A3B-PLE-Q4.gguf` (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) — SHA-256 `2d98fe1c307fa80497dfc5e10ac47afddee0154a210f420431fe51831cda2c60` *(recommended for consumer PCs; verified practically lossless vs Q8 PLE: `+0.0007` KLD, `91.50%` BFCL, `90.24%` HumanEval+)*
  - [`Qwen4-35B-A3B-PLE-Q8_0.gguf` (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true) — SHA-256 `d40e5a44c5859d1a9c215c219feb1108d212898f8f3b74565703e3147d7bbf56` *(recommended for 48 GB+ workstations)*
- **Verification:** [SHA256SUMS](SHA256SUMS) · [Provenance & BF16 Merge Audit](docs/PROVENANCE.md) · [Quantization Recipes](recipes/)
- **Setup Guides:** [Linux / ROCm & High-VRAM Setup](docs/RUNTIME.md) · [Windows / NVIDIA Consumer GPU Guide](docs/WINDOWS.md) · [Windows Strata One-Click Launcher (`scripts/start-qwen4-strata-windows.ps1`)](scripts/start-qwen4-strata-windows.ps1)

---

## Architecture-Aware Quantization Design

1. **Exact Offline FP32 → BF16 Merge (`310/310` Tensors Audited):** Matches upstream `bf16_merge_audit_v30.json` (`40` Full-Attention + `150` Gated-DeltaNet + `120` Shared-Expert MLP; `mean_rel_dW_fp32 = 0.010028`, `bf16_pct_changed_mean = 78.92%`; see [`recipes/merge_audit.json`](recipes/merge_audit.json)).
2. **Layer-Wise Precision Protection:**
   - **80 Control-Flow Tensors:** `BF16` across all tiers (Hyper-Connections, QSA Indexer, DeltaNet `ssm_beta_alpha`, PLE value/conv1d).
   - **310 Pi-Agent v3 Core Tensors:** `Q8_0` (`Q6-Mixed` / `Q4-Mixed`) or `Q6_K` (`IQ3-Mixed`).
   - **Edge MoE Layers (`blk.0–3, 36–39` or `0–2, 37–39`):** Higher precision (`Q8_0/Q6_K`, `Q5_K`, or `IQ4_NL/XS`).
   - **Leak-Free 250-Chunk Bilingual + Thinking `imatrix`:** 650 balanced ZH/EN plain + `<think>` samples with 0% overlap against KL evaluation slices.
3. **Zero-Requantize Strata Compatibility:** Verified via `qwen4_split_gguf.py` + `iq_pack.py --compat-bf16` — all 10,240 routed experts, 310 Pi core tensors, and 80/81 control-flow tensors are served byte-exact (only `blk.1.ple_conv1d.weight` rounds `BF16 → F16`, `max |err| = 2.98e-08`).

---

## Verified Quality Evaluations

### 1. Four-Quadrant Full-Vocab KL Divergence (vs Exact `BF16+Pi + PLE-Q8_0`)

Measured with `llama-perplexity --kl-divergence` (`-c 512 -b 512 -ub 512`) across 4 independent held-out slices (`zh_plain`, `zh_think`, `en_plain`, `en_think`):

| Tier (PLE) | `zh_plain` KLD | `zh_think` KLD | `en_plain` KLD | `en_think` KLD | Top-1 Match Range | ZH/EN Ratio (plain / think) |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| **`Q6-Mixed` (PLE-Q8)** | **0.00418** | **0.00499** | **0.00284** | **0.00322** | **95.69% – 99.22%** | 1.47× / 1.55× |
| **`Q4-Mixed` (PLE-Q8)** | **0.00973** | **0.01177** | **0.00746** | **0.00788** | **93.47% – 98.43%** | 1.31× / 1.49× |
| **`Q4-Mixed` (PLE-Q4)** | **0.01041** | **0.01262** | **0.00825** | **0.01158** | **93.24% – 98.43%** | 1.26× / 1.09× |
| **`Q4K-Mixed` (PLE-Q8)** | **0.01776** | **0.02155** | **0.01219** | **0.01222** | **92.02% – 98.61%** | 1.46× / 1.76× |
| **`Q4K-Mixed` (PLE-Q4)** | **0.01806** | **0.02168** | **0.01532** | **0.01409** | **91.88% – 98.30%** | 1.18× / 1.54× |
| **`IQ3-Mixed` (PLE-Q8)** | **0.02731** | **0.03241** | **0.02012** | **0.02156** | **90.57% – 98.04%** | 1.36× / 1.50× |

*Reference:* Upstream author-measured `Stock UD-IQ4_XS vs Q8_0` WikiText-2 KL noise is `0.0642`, and `v3.0 UD-IQ4_XS vs Q8_0` is `0.0288`. All three tiers show healthy `think/plain` ratios (`1.06×–1.21×`) with zero thinking-chain degradation.

### 2. BFCL v3 (400 Tasks) & HumanEval / HumanEval+ (164 Tasks)

Benchmarked against authoritative upstream references (`llama.cpp`, `8K`, `temp=0`, `seed=31415`, `reasoning_effort="none"`, `0` errors, `0` length truncations; HumanEval+ scored in isolated EvalPlus v0.1.10 WASI sandbox with 30s timeout recheck):

| Model | Main Size | BFCL `parallel` (200) | BFCL `parallel_multiple` (200) | **BFCL Total (400)** | **HumanEval (base)** | **HumanEval+ (plus)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Official Stock `UD-IQ4_XS` *(upstream)* | — | 64.50% (129) | 77.00% (154) | **70.75% (283)** | — | 87.80% (144) |
| Author Official `v3.0 UD-IQ4_XS` *(upstream)* | — | 93.00% (186) | 89.50% (179) | **91.25% (365)** | — | 88.41% (145) |
| **`Q6-Mixed` (PLE-Q8)** | 26.15 GiB | 93.00% (186) | 89.00% (178) | **91.00% (364)** | 92.68% (152) | **88.41% (145)** |
| **`Q4-Mixed` (PLE-Q8)** | 20.08 GiB | **93.50% (187)** | **90.50% (181)** | **92.00% (368)** | 93.29% (153) | **88.41% (145)** |
| **`Q4-Mixed` (PLE-Q4)** | 20.08 GiB | 93.00% (186) | 90.00% (180) | **91.50% (366)** | **94.51% (155)** | **90.24% (148)** |
| **`Q4K-Mixed` (PLE-Q4)** | 17.76 GiB | **95.00% (190)** | 88.00% (176) | **91.50% (366)** | 93.29% (153) | **89.02% (146)** |
| **`IQ3-Mixed` (PLE-Q8)** | 15.17 GiB | 92.50% (185) | 90.00% (180) | **91.25% (365)** | 92.68% (152) | **89.02% (146)** |

*Paired McNemar check:* `Q4-Mixed` and `Q6-Mixed` agree on `394/400 (98.5%)` BFCL tasks (`exact p = 0.219`, statistically tied at the ~91–92% Pi-Agent v3 ceiling).

### 3. Long-Context 3-Needle Retrieval & Deep Thinking (`high` / `xhigh`)

Tested on AMD Radeon PRO W7900D 48 GiB (`llama-server`, `-fa on -ctk q8_0 -ctv q8_0 -lzm on`, bare without MTP):

| Tier | Context | Prompt Tokens | Prefill tok/s | Decode tok/s | Peak VRAM | 3-Needle Ordered Recall |
| :--- | :---: | ---: | ---: | ---: | ---: | :---: |
| **`IQ3-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,812.3 / 858.3 | 56.6 / 34.7 | **17.1 / 20.4 GiB** | **3/3 & 3/3 Exact** |
| **`Q4K-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,811.7 / 857.8 | 55.8 / 34.4 | **19.7 / 23.0 GiB** | **3/3 & 3/3 Exact** |
| **`Q4-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,971.7 / 889.5 | 53.1 / 33.1 | **22.0 / 25.3 GiB** | **3/3 & 3/3 Exact** |
| **`Q6-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,905.4 / 876.1 | 53.8 / 33.5 | **28.1 / 31.5 GiB** | **3/3 & 3/3 Exact** |

All three tiers also passed `reasoning_effort="high"` and `"xhigh"` multi-step logic & number-theory proof checks with clean, loop-free reasoning chains.

### 4. Full GPQA-Diamond (198 Tasks, `xhigh`, Local RTX 4060 8 GiB)

Zero-shot `pass@1` evaluated directly against the model endpoint (bypassing Pi Agent) on **NVIDIA RTX 4060 Laptop 8 GiB + 32 GiB RAM** with Strata `0.1.77` + DFlash2 (`Q4K-Mixed` + `PLE-Q4`, `96K` context, official Qwen4 sampling: `reasoning_effort=xhigh`, `temp=1.0`, `top_p=0.95`, `top_k=20`, `min_p=0`, `pp=0`, `rp=1.0`, `seed=42`; full contamination-free log in [eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md) & [JSON](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.json)):

| Scope / Domain | All Items (198) | Naturally Completed *(No 48K Cap)* | Hit Strata 48K Guard | Throughput & Stability |
| :--- | :---: | :---: | :---: | :--- |
| **Overall GPQA-Diamond** | **`84.34%` (167/198)** | **`87.57%` (162/185)** | `38.5%` (5/13) | **`82.8 tok/s`** mean (`115.9` peak) · `1.53M` tok in `5.39 h` · `0` errors |
| **Physics** | **`95.3%` (82/86)** | **`95.3%` (81/85)** | `1/1` | Up from `90.7%` (78/86) on legacy v0.1.0 |
| **Chemistry** | `80.6%` (75/93) | **`85.5%` (71/83)** | `4/10` | `10` long organic synthesis items hit the 48K reasoning guard |
| **Biology** | `52.6%` (10/19) | `58.8%` (10/17) | `0/2` | Known domain trade-off of `Pi-Agent-LoRA v3.0` + coding-focused `imatrix` + `PLE-Q4` |

*Honest note vs Stock BF16 references (`86.9%` HF community / `88.72%` ISTA-DASLab 3-run `xhigh` uncapped):* On naturally completed items without Strata's 96K-context `49,152`-token reasoning cap, `Q4K-Mixed` reaches **`87.57%`** (`-1.15%` vs Stock BF16) with **`95.3%` Physics**. The overall `84.34%` gap comes from `13` items hitting the 48K cap (`8` errors) and Biology (`52.6%`) reflecting the coding-specialized LoRA & `imatrix` calibration — both targeted in our upcoming **v4** full-256-expert balanced release.

---

## Verified Speed Benchmarks (Cloud 48GB & Local RTX 4060 8GB)

### AMD Radeon PRO W7900D 48 GiB (Linux ROCm)

| Engine & Speculative Mode | Tier (Context) | ZH Chat | Python Code | Thinking (`high`) | Peak VRAM |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **Strata Linux `0.1.76` + DFlash2** | `IQ3-Mixed` (8K) | 98.9 tok/s | **174.9 tok/s** | **122.8 tok/s** | 18.0 GiB |
| **Strata Linux `0.1.76` + DFlash2** | `Q4-Mixed` (8K / 64K) | **105.1 / 106.1 tok/s** | **161.5 / 163.8 tok/s** | **115.5 / 116.8 tok/s** | 24.5 / 25.3 GiB |
| **Strata Linux `0.1.76` + DFlash2** | `Q6-Mixed` (8K) | **109.2 tok/s** | **156.8 tok/s** | 116.4 tok/s | 30.1 GiB |
| **Strata Linux `0.1.76` + MTP** | `Q4-Mixed` / `Q6-Mixed` (8K) | 104.5 / 106.8 tok/s | 156.6 / 151.3 tok/s | **121.8 / 123.6 tok/s** | 24.5 / 30.1 GiB |
| **`llama-server` + MTP (`Q8_0`)** | `IQ3` / `Q4` / `Q6` (8K) | 90.7 / 85.4 / 89.7 tok/s | 128.5 / 126.8 / 122.5 tok/s | 110.8 / 111.2 / 106.6 tok/s | 17.9 / 22.9 / 29.0 GiB |
| `llama-server` (bare, no MTP) | `IQ3` / `Q4` / `Q6` (8K) | 71.5 / 65.4 / 66.7 tok/s | 71.3 / 65.6 / 66.6 tok/s | 71.2 / 65.4 / 66.4 tok/s | 16.1 / 21.1 / 27.2 GiB |

### NVIDIA RTX 4060 Laptop 8 GiB + 32 GiB RAM (Windows, `PLE-Q4`)

> **🔥 Tuning Breakthrough (Intel Hybrid CPU + 8 GB GPU + 32 GB RAM):** On hybrid Intel CPUs (P+E cores), Strata's default 15-thread pool mixes slow E-cores into the per-layer barrier, cutting speed by >2.6×. Passing **`--pool-affinity p-cores`** (no BIOS change needed; standard all-big-core AMD Ryzen CPUs don't have E-core stalls and can stay on default `--pool-affinity all`) together with **`STRATA_RESIDENT_HEADROOM_GIB=5.5`** (staying safely under Windows' ~14.3 GiB per-process `cudaHostAlloc` pinned-memory ceiling while keeping 100% of `Q4K-Mixed` experts resident in VRAM + pinned RAM) jumps decode from `21–33 tok/s` to **`57.7–87.3 tok/s`** with **`0` expert file reads** and **`0.38–0.84 s` TTFT**! Full A/B breakdown and copy-paste commands in [docs/WINDOWS.md](docs/WINDOWS.md).

| Tier & Engine Config | Context | ZH Chat | Python Code | Thinking (`high`) | Parallel Tool Call | Peak VRAM | Disk Read / Req |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`Q4K-Mixed` · Strata `0.1.77` + DFlash2** (`--pool-affinity p-cores`, `HEADROOM=5.5G`, `--ple-io direct`) | 8K | **57.7 tok/s** *(TTFT 0.38s)* | **87.3 tok/s** *(TTFT 0.61s)* | **72.9 tok/s** *(TTFT 0.67s)* | **58.7 tok/s** *(PP 289)* | **7.09 GiB** | **0 expert reads** *(7–13 MiB PLE)* |
| **`Q4K-Mixed` · Strata `0.1.77` + DFlash2** (`p-cores`, `--prompt-cache 1`, `HEADROOM=5.5G`) | **96K ★ / 128K** | **50.4 tok/s** *(64K)* | **73.9 / 67.8 tok/s** *(96K/128K)* | **74.7–79.1 tok/s** *(49K ctx)* | **42.1 tok/s** *(64K)* | **6.73 / 6.84 GiB** | `14.4 GiB` WS *(5.2 GiB RAM free)* |
| `Q4K-Mixed` · Strata `0.1.77` + DFlash2 *(default 15-thread hybrid)* | 8K | 21.2 tok/s | 32.6 tok/s | 27.8 tok/s | 20.6 tok/s | 6.88 GiB | 7.7–13.1 MiB *(0 GB 8K plan)* |
| **`Q4K-Mixed` · Strata `0.1.77` + MTP** (`--ple-io direct`) | 8K | 17.5 tok/s | 20.7 tok/s | 17.2 tok/s | **25.4 tok/s** | **6.90 GiB** | 7.4–11.4 MiB *(0 GB 8K plan)* |
| **`Q4K-Mixed` · `llama-server.exe b12973` + MTP** (`--n-cpu-moe 39 -t 8`) | 64K | **23.3 tok/s** | **29.3–34.3 tok/s** | **30.7 tok/s** | — | **6.70 GiB** | 0 (mmap) |
| `Q4-Mixed` · Strata `0.1.77` + DFlash2 (`--ple-io direct`) | 8K | 14.8 tok/s | 30.3 tok/s | **29.0 tok/s** | 23.1 tok/s | 7.19 GiB | 7.7–13.6 MiB |
| `Q4-Mixed` · Strata `0.1.77` + MTP (`--ple-io direct`) | 8K / 32K / 64K | 18.0 tok/s | 27.9 / 29.1 / **44.7 tok/s** | 21.4 tok/s | 24.8 tok/s | 7.12–7.26 GiB | 8.2–11.6 MiB |
| `Q4-Mixed` · `llama-server.exe b12973` + MTP (`--n-cpu-moe 39 -t 8`) | 64K | 18.0 tok/s | 22.3–32.6 tok/s | 24.8 tok/s | — | 6.65–6.71 GiB | 0 (mmap) |

---

## Attribution & License

- **Base Model:** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Apache 2.0)
- **Adapter:** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v3.0 (Apache 2.0)
- **License:** Apache 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE))
