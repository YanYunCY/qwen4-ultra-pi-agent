# Runtime setup

For the documented Radeon path, use the pinned q4lite fork, Strata control 0.1.76, and ROCm. Use the upstream Q8 PLE and tokenizer alongside the merged trunk pack. The pack is not a PEFT folder, GGUF, or an independently loadable Transformers checkpoint.

Generate an isolated localhost-only config with absolute input paths:

```bash
python scripts/make_profile.py \
  --engine /path/to/strata-q4-lite --model /path/to/Qwen4-35B-A3B-Ultra-Pi-Agent-v3.strata \
  --ple /path/to/Qwen4-35B-A3B-PLE-Q8_0.gguf --tokenizer /path/to/tokenizer \
  --dflash2 /path/to/model.safetensors
```

The printed command launches a loopback-only server. Add `--parallel 2` to the profile generator to replicate the two-slot 8K evaluation. Only serial requests were sent during that evaluation. Choose a single drafter; omit `--dflash2` for a no-DFlash baseline. The recommended release default and long-context verification results will be documented with the release.
