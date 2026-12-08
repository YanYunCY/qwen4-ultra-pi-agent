# Runtime setup

For the documented Radeon path, use the pinned q4lite fork, Strata control 0.1.76, and ROCm. Use the upstream Q8 PLE and tokenizer alongside the merged trunk pack. The pack is not a PEFT folder, GGUF, or an independently loadable Transformers checkpoint.

Generate an isolated localhost-only config with absolute input paths:

```bash
python scripts/make_profile.py \
  --engine /path/to/strata-q4-lite --model /path/to/Qwen4-35B-A3B-Ultra-Pi-Agent-v3.strata \
  --ple /path/to/Qwen4-35B-A3B-PLE-Q8_0.gguf --tokenizer /path/to/tokenizer \
  --dflash2 /path/to/model.safetensors
```

The printed command launches a loopback-only server. The default profile uses a 1,048,576-token context and a 262,144-token default output budget, with one slot. Add `--context 8192 --parallel 2` to replicate the two-slot benchmark profile, or use a smaller context to reduce resource requirements. Only serial requests were sent during that evaluation. Choose a single drafter; omit `--dflash2` for a no-DFlash baseline. For MTP alone, replace `--dflash2 /path/to/model.safetensors` with `--mtp /path/to/Qwen4-35B-A3B-MTP.strata`. The verified long-context profile uses DFlash2 alone. To reproduce its single-request smoke test run `python eval/context/probe.py quick` and then `python eval/context/probe.py full`. A 1M service with more than one active slot is unverified. The context budget covers both prompt and output; the 256K setting is a default, not a claim of guaranteed generation at that length or a hard rejection threshold for every explicit client override.
