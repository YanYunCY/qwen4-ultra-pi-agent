# Rebuilding v4.1 Uncensored

Source: v4-Standard BF16 (`--no-ple --no-nextn`), i.e. Qwen/Qwen4-35B-A3B + Pi-Agent LoRA v3.0 merged at alpha 1.0.
Adapter: `AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF` @ `dbc6fe05`, file `recompute-20261205/Qwen4-35B-A3B-Uncensored-LoRA.gguf`
(sha256 `5f059464...`, rank-1 projection per site, lora_alpha 1, published runtime scale 1.5).

```bash
python atomic_project.py apply --lora recompute/Qwen4-35B-A3B-Uncensored-LoRA.gguf --src v4_standard_bf16_nople.gguf \
  --dst v41_unc_bf16_nople.gguf --mult 1.5 --extra r22_on.f32:1.0 --extra r22_offp.f32:1.0
llama-quantize --imatrix v4_golden_final.imatrix.gguf --tensor-type-file ../v4/q4k_mixed.txt v41_unc_bf16_nople.gguf out.gguf Q4_K_M
```

`fit_rec.json`: the adapter matches the exact projection form on our weights (c = 0.996-1.001, worst residual 0.032).
`r22_on.f32` / `r22_offp.f32`: 2048-d float32 directions, cumulative module output at layer 22 of the a15s candidate,
mean(harmful) - mean(benign), EN and ZH weighted equally, thinking-on template and thinking-off template (orthogonalized
against the first). Prompts: `build_r2_prompts.py` (v4 extraction split + ChiKoi7 train split + `zh_benign.txt`; none is in the test suite).
Each is removed from the same 122 writer tensors after orthogonalizing against the site's AtomicChat direction.
