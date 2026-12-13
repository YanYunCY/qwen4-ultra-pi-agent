# Rebuilding v4.2 Uncensored from v4-Standard BF16

v4.2 Uncensored applies an orthogonal two-part weight-space edit directly onto `v4_standard_bf16_nople.gguf` (merged `Qwen/Qwen4-35B-A3B` + `Pi-Agent-LoRA v3.0`, α=1.0) in a single FP32 pass + single BF16 round (`< 2.5 GiB` peak RAM via streaming `bake_hybrid.py`), then quantizes with the exact same `v4_golden_final.imatrix.gguf` and `recipes/v4/{iq3,q4k,q4,q6}_mixed.txt` recipes.

## Upstream Apache-2.0 components
1. `yanauto/Qwen4-35B-A3B-Heretic` — `edit_basis_v2.safetensors` (`M06_ksoOff_k32_b07_t51`, Apache 2.0): L8–L33 bilingual Rank-3 orthogonal basis with MMLU knowledge-subspace orthogonalization (KSO k=32), column-norm preservation, 256-expert router affinity scaling, `alpha_shared = 0.0`, applied at **`scale = 0.45`**.
2. `OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF` — `lora/Qwen4-35B-A3B-Uncensored-Heretic-v3-LoRA.gguf` (Apache 2.0): L18–L39 44 dense 2D projections (0 routed experts touched), applied at **`scale = 1.00`** (`s_os_attn=1.00`, `s_os_shexp=1.00`).

## Exact commands
```bash
python3 recipes/v42/bake_hybrid.py \
  v4_standard_bf16_nople.gguf \
  v42_unc_bf16_nople.gguf \
  yanauto_edit_basis_v2.safetensors 0.45 \
  os_heretic_v3_lora.gguf 1.00 1.00

for pair in "q4k Q4K" "q4 Q4" "iq3 IQ3" "q6 Q6"; do
  set -- $pair
  llama-quantize --imatrix imatrix/v4_golden_final.imatrix.gguf \
    --tensor-type-file recipes/v4/${1}_mixed.txt \
    v42_unc_bf16_nople.gguf \
    Qwen4-35B-A3B-v4.2-Uncensored-${2}-Mixed.gguf Q4_K_M 96
done
```
