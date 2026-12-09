# Qwen4-35B-A3B Ultra + Pi-Agent v3

An independent native Strata Ultra derivative for local coding agents. It integrates James Arslan’s Pi-Agent v3 adapter into the Ultra trunk offline and leaves the routed experts unchanged. The acceleration engine and its draft model are separate; this is a native `.strata` pack, not GGUF or a standalone LoRA.

## Which download should I use?

- **Reproduce the Radeon results:** use this native Strata Ultra + Pi pack, upstream Q8 PLE and tokenizer, and the pinned Linux/ROCm setup in [Runtime setup](docs/RUNTIME.md). The tested card was a 48 GiB Radeon W7900D. The download size is not a VRAM requirement.
- **Windows with an 8 GiB RTX 4060:** do **not** download the Ultra pack expecting fast daily inference. With Q4 PLE, a single slot and 8K context, the native Strata CUDA engine decoded at 4.9–7.1 tokens/s in three short tests on an RTX 4060 Laptop GPU with 32 GB RAM. The 19.41 GiB mixed pack decoded at 10.9–13.6 tokens/s in the same smoke test with no observed SSD reads during the measured requests. Drafting was off for both. The mixed weights are not linked here; neither result validates long-context performance or a fast low-VRAM release.
- **Practical low-VRAM starting point today:** use the [upstream Qwen4 Q4_K_M GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) with [llama.cpp CPU MoE placement](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) and a compatible MTP configuration. To try Pi-Agent, see the [adapter author's GGUF instructions](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA#4-files--quickstart-usage). That is a separate upstream-based option, not the downloadable `.strata` in this repository or a performance claim for the adapter.

## Downloads and PLE profiles

Choose **one main `.strata` file** and **one PLE companion**. The PLE is shared across profiles and comes from Strata upstream; it is not bundled or re-uploaded here. You do not need both PLE files.

| Main weights | PLE | Approx. total download | Validation / availability |
| --- | --- | ---: | --- |
| Ultra + Pi (28.08 GB) | Q8 | 49.84 GB | Released; 48 GiB Radeon evaluation profile |
| Ultra + Pi (28.08 GB) | Q4 | 39.60 GB | Released; Windows/CUDA smoke-tested on an 8 GiB RTX 4060 + 32 GB RAM, with substantial disk offload |
| Mixed-precision Pi (20.84 GB) | Q8 | 42.60 GB | GPQA physics measured; weights not published |
| Mixed-precision Pi (20.84 GB) | Q4 | 32.36 GB | RTX 4060 Laptop (8 GiB) smoke-tested at 8K; weights not published |

Figures are disk download sizes (decimal GB), **not VRAM requirements**; tokenizer files and optional acceleration/vision assets are not included. The mixed-precision candidate retains the Pi-merged trunk and recodes routed experts; the published scores apply only to the tested profile.

- **Main weights:** [Download Ultra + Pi (.strata)](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Ultra-Pi-Agent-v3/resolve/main/Qwen4-35B-A3B-Ultra-Pi-Agent-v3.strata?download=true).
- **Choose one PLE:** [Download Q4 PLE (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) or [Download Q8 PLE (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true).
- **Tokenizer:** use the [pinned upstream tokenizer directory](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/be0314cb8e869650794a139c336a62af475ec561/tokenizer). Keep `tokenizer/` and the selected PLE next to the main weight file when using Strata with a custom `--model-path`.

With the [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli), run the main-weight command **only if needed**, then run **one** PLE command. Run them in the directory where you want the files; the PLE command includes the tokenizer.

```sh
# Main weight (skip if already downloaded)
hf download Yanyun233/Qwen4-35B-A3B-Ultra-Pi-Agent-v3 Qwen4-35B-A3B-Ultra-Pi-Agent-v3.strata --local-dir .

# Q4 PLE + tokenizer (use this OR the Q8 command)
hf download strata-engine/Qwen4-35B-A3B-Strata Qwen4-35B-A3B-PLE-Q4.gguf tokenizer/SHA256SUMS.txt tokenizer/chat_template.jinja tokenizer/generation_config.json tokenizer/tiktoken.model tokenizer/tokenizer.json tokenizer/tokenizer_config.json --revision be0314cb8e869650794a139c336a62af475ec561 --local-dir .

# Q8 PLE + tokenizer (use this OR the Q4 command)
hf download strata-engine/Qwen4-35B-A3B-Strata Qwen4-35B-A3B-PLE-Q8_0.gguf tokenizer/SHA256SUMS.txt tokenizer/chat_template.jinja tokenizer/generation_config.json tokenizer/tiktoken.model tokenizer/tokenizer.json tokenizer/tokenizer_config.json --revision be0314cb8e869650794a139c336a62af475ec561 --local-dir .
```

Check the [release weight SHA-256](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/SHA256SUMS) and [upstream PLE SHA-256](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/SHA256SUMS.txt). See the [Windows guide](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/docs/WINDOWS.md) or [ROCm runtime setup](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/docs/RUNTIME.md) for local setup.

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

For local setup, see [ROCm runtime setup](docs/RUNTIME.md) or the [Windows/NVIDIA smoke-test guide](docs/WINDOWS.md).

## GPQA Diamond physics (highest effort)

On the same 86-question physics subset of GPQA Diamond (198 total), **Ultra + Pi scored 78/86 (90.7%)** and the **19.41 GiB mixed-precision Pi candidate scored 79/86 (91.9%)**. The candidate got three questions right that Ultra missed and missed two that Ultra got right: a net gain of one. This is not evidence of a general quality improvement or of lossless quantization.

| Metric | Ultra + Pi | Mixed-precision Pi |
| --- | ---: | ---: |
| Correct answers | 78/86 (90.7%) | 79/86 (91.9%) |
| Final timeouts, errors or output truncations | 0 | 0 |
| Completed answers retained from the earlier run | 83 | 11 |
| Items run without a request deadline in the follow-up | 3 | 75 |
| Longest completion | 196,881 tokens | 197,154 tokens |

Both used the same Radeon W7900D (48 GiB), ROCm 7.2.4, tuned Strata fork, Q8 PLE, DFlash2 configured, native MTP off, one slot, 1,048,576-token context cap, 262,144-token completion cap, `xhigh`, temperature 0, and seed 31415. Long requests used a separate 196,608-token reasoning budget. The configured caps are not the lengths of every request. The [simple-evals prompt and answer parser](https://github.com/openai/simple-evals/blob/main/gpqa_eval.py), questions and choice order were matched. This subset is not a full GPQA Diamond score or a direct comparison to the official Qwen score. It does not cover Q4 PLE or 4060 Lite.

[Paired scores and exact configuration](eval/gpqa/physics-xhigh-mixed-paired-2026-12-09.json) · [Ultra + Pi numeric per-item results](eval/gpqa/physics-xhigh-2026-12-08.json). No benchmark prompts, answer keys or model outputs are distributed. The highest-effort supplement is separate from the 8K tool and code results above.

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
