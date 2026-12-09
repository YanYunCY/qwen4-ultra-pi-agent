# Provenance and Integrity

All release artifacts in this repository are built from the official BF16 base weights and the official PEFT LoRA adapter via **exact offline FP32→BF16 merging**, followed by **leak-free 250-chunk bilingual/thinking `imatrix` mixed-precision quantization** into standalone `--no-ple --no-nextn` GGUF files.

## Source Weights & Shared Sidecars

| Component | Pinned Source / Revision | SHA-256 |
| :--- | :--- | :--- |
| Base Model (BF16) | [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/e45bb9529f2e6c3f4c2c91984926a3e1619f296d) (`e45bb952`) | Official HF safetensors |
| PEFT Adapter (Pi-Agent v3.0) | [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA/tree/08c9142cf20b32dc9ac303db03bb4472193cc757) (`08c9142c`) | `77d2815665fcc98f44d864e1e4019a1076de56e6fa0fa843b346ce7386b66c36` (`adapter_model.safetensors`) |
| Shared Q4 PLE Sidecar (11.52 GB) | [`strata-engine/Qwen4-35B-A3B-Strata`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/be0314cb8e869650794a139c336a62af475ec561) | `2d98fe1c307fa80497dfc5e10ac47afddee0154a210f420431fe51831cda2c60` |
| Shared Q8 PLE Sidecar (21.76 GB) | [`strata-engine/Qwen4-35B-A3B-Strata`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/be0314cb8e869650794a139c336a62af475ec561) | `d40e5a44c5859d1a9c215c219feb1108d212898f8f3b74565703e3147d7bbf56` |
| Optional DFlash2 Drafter | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/e2d573467f835d61d460885e34eb2b0fdd52f187) | Packed `q4_0-selq4` (213 MiB) |
| Optional MTP Drafter | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) (`MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf` / `Q4_K_M`) | Upstream MTP GGUF |

## Released Mixed-Precision GGUF Artifacts

Published at [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF):

| File | Exact Bytes | GiB | BPW | Recipe | SHA-256 |
| :--- | ---: | ---: | ---: | :--- | :--- |
| `Qwen4-35B-A3B-Pi-Agent-v3-IQ3-Mixed.gguf` | 16,293,092,640 | 15.17 | 3.72 | [`recipes/iq3_mixed.txt`](../recipes/iq3_mixed.txt) | `ad3da6234ae10ca622fd22dac4835e6a9804ce882e3c9e3f07242c7e87112ee0` |
| `Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf` | 19,070,713,120 | 17.76 | 4.35 | [`recipes/q4k_mixed.txt`](../recipes/q4k_mixed.txt) | `ad2d26d990734729392daebf53f0d7b0d058b0d5d0e041775a45f5a7d647ecee` |
| `Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf` | 21,562,129,696 | 20.08 | 4.92 | [`recipes/q4_mixed.txt`](../recipes/q4_mixed.txt) | `7f1416ec6b384fa296f406a21747ae23f84e9a4a3e5c800cb43b763c8d3ee837` |
| `Qwen4-35B-A3B-Pi-Agent-v3-Q6-Mixed.gguf` | 28,083,141,920 | 26.15 | 6.41 | [`recipes/q6_mixed.txt`](../recipes/q6_mixed.txt) | `69dec5eb58d2325209a650680be986c887d8ec8cec22e15efae36ddc775e591c` |

## BF16 Merge Audit

Recorded in [`recipes/merge_audit.json`](../recipes/merge_audit.json) and matching upstream `bf16_merge_audit_v30.json`:
- **Tensors merged**: `310 / 310` (`40` Full-Attention + `150` Gated-DeltaNet + `120` Shared-Expert MLP); all 10,240 routed MoE experts, router gates, and PLE table remain untouched prior to quantization.
- **FP32 / BF16 delta**: `total_dW_F_fp32 = 9.5295`, `mean_rel_dW_fp32 = 0.010028`, `mean_rel_dW_bf16 = 0.010122`, `bf16_pct_changed_mean = 78.92%` (`min 57.39%` / `max 93.10%`).
- **Dual-Engine Strata Compatibility**: Verified with Strata `0.2.29` (`qwen4_split_gguf.py` + `iq_pack.py --compat-bf16`). All 10,240 routed experts, 310 Pi core tensors, and 80/81 control-flow tensors are served byte-exact without requantization; only `blk.1.ple_conv1d.weight` rounds `BF16 → F16` (`max |err| = 2.98e-08`).
