# Qwen4-35B-A3B Ultra + Pi-Agent v3

An independent native Strata Ultra derivative for local coding agents. It integrates James Arslan’s Pi-Agent v3 adapter into the Ultra trunk offline and leaves the routed experts unchanged. The acceleration engine and its draft model are separate; this is a native `.strata` pack, not GGUF or a standalone LoRA.

## Measured results

Same Radeon W7900D (48 GiB), same tuned Strata fork, Q8 PLE, int8 KV, DFlash2 on, native MTP off. These quality scores use an 8,192-token context, greedy decoding and thinking disabled.

| Metric | Tuned Ultra baseline | Same engine + merged Pi-Agent |
| --- | ---: | ---: |
| BFCL v3 parallel | 124/200 (62.0%) | 186/200 (93.0%) |
| BFCL v3 parallel_multiple | 152/200 (76.0%) | 177/200 (88.5%) |
| Combined (these two splits only) | 276/400 (69.0%) | 363/400 (90.75%) |
| HumanEval base, pass@1 | 154/164 | 154/164 |
| HumanEval+, pass@1 | 147/164 | 147/164 |
| Median decode, 4 exact code edits | 203.33 tok/s | 209.22 tok/s |

BFCL median wall times were 1.773 → 1.630 s and 2.229 → 2.061 s, respectively. No request failures or output truncation on the two splits. All four code edits returned byte-identical outputs; throughput on four prompts is not a general speed claim. HumanEval+ used the official cases with an independent WASM evaluator, not the leaderboard runner. This is a tool-calling improvement on two specific splits, not proof of a general coding gain. See [eval/](eval/) for pinned inputs, scripts and aggregates.

For local setup, see [ROCm runtime setup](docs/RUNTIME.md) or the [Windows/NVIDIA first-run guide (unverified)](docs/WINDOWS.md).

## GPQA Diamond physics (highest effort)

**78/86 correct (90.7%)** on the 86-question physics subset of GPQA Diamond (198 total), using the [simple-evals prompt and answer parser](https://github.com/openai/simple-evals/blob/main/gpqa_eval.py). This is an independent subset result, not a full GPQA Diamond score or a comparison to the official Qwen score.

| Setting | Value |
| --- | --- |
| GPU / runtime | Radeon W7900D 48 GiB, ROCm 7.2.4, tuned Strata fork, Q8 PLE |
| Generation | 1,048,576-token context; up to 262,144 completion tokens; `xhigh`; temperature 0; seed 31415 |
| Resume policy | 83 completed responses retained from the original 240-second-deadline run; 3 timed-out items rerun without a deadline, all correct |
| Final outcomes | 86 parsed answers, 0 errors/timeouts in the final records; all ended with `stop`, none with `length` |
| Longest completion | 196,881 generated tokens; long requests used a separate 196,608-token reasoning budget |

The configured limits are not the lengths of every request. Timing excludes discarded attempts and is not an uninterrupted wall-clock comparison. DFlash2 was configured and native MTP was off; no draft-acceptance telemetry was collected. This highest-effort result is separate from the 8K tool and code tests above. The mixed-precision candidate comparison is not yet complete.

[Configuration, source hashes, and numeric per-item results](eval/gpqa/physics-xhigh-2026-12-08.json). No benchmark prompts, answers, or thinking traces are included.

## Long context

The release profile defaults to **1,048,576 context tokens** and a **262,144-token default output budget** on the tested configuration. In a synthetic retrieval smoke test with DFlash2 enabled and MTP off, the model found all three ordered markers in **998,441 prompt tokens** in **1,147.99 s** (24 generated tokens). A separate short request with `max_completion_tokens=262144` was accepted, not a 262,144-token generation test. Prompt and completion share the context budget. This single probe does not establish broad long-context quality. See [the probe and measurement](eval/context/).

## Rebuild the pack

1. Verify the exact Ultra input and PEFT adapter against [the provenance table](docs/PROVENANCE.md). Download the PEFT `adapter_config.json` and `adapter_model.safetensors` into a dedicated working directory; do not use a premerged GGUF.
2. Check out the pinned Strata fork outside the repository. Install NumPy and the pack tool's runtime dependencies in an isolated Python environment.
3. In the adapter directory, run the preflight, then write a separate copy. The destination must not exist and needs 28.1 GB of free space.

```bash
export STRATA_SRC=/absolute/path/to/pinned-Strata
python /path/to/scripts/native_merge.py --src /path/to/Qwen4-35B-A3B-Ultra.strata
python /path/to/scripts/native_merge.py --src /path/to/Qwen4-35B-A3B-Ultra.strata --dst Qwen4-35B-A3B-Ultra-Pi-Agent-v3.strata
sha256sum -c /path/to/SHA256SUMS
```

## Scope

Single-device validation on Linux + ROCm. No claim of comparable results on other backends, full BFCL coverage, or long-output generation quality. Run agents with least privilege and review generated tool calls before executing them. See [LICENSE](LICENSE) and [NOTICE](NOTICE). [Hugging Face weights](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Ultra-Pi-Agent-v3).

### Draft mode comparison (same merged weights)

All four modes reproduced the same four exact-edit outputs and scored 12/12 on a small synthetic tool smoke test. Median edit decode: no sidecar 84.90, native MTP 158.78, DFlash2 209.38, both sidecars 199.66 tok/s. On this ROCm card we prefer DFlash2 alone. The q4lite path tested here can load both sidecars, but does not add their speeds or use both to propose the same next tokens. This is not a full mode-wise HumanEval+ or BFCL rerun. See [draft-modes.json](eval/speed/draft-modes.json).
