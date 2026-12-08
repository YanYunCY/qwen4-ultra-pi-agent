# Provenance and integrity

| Component | Pinned source | SHA-256 (artifact bytes) |
| --- | --- | --- |
| Base Ultra pack | [strata-engine/Qwen4-35B-A3B-Strata](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/be0314cb8e869650794a139c336a62af475ec561) | `63c6473c4e561457590e9b209ad6b0366011a60fdec12f6d74781e2bb2205438` |
| PEFT Pi-Agent v3 | [jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA/tree/08c9142cf20b32dc9ac303db03bb4472193cc757) | `77d2815665fcc98f44d864e1e4019a1076de56e6fa0fa843b346ce7386b66c36` |
| Merged native pack | 28,078,309,376 bytes | `8388d9621194ae1f072bf1677d68aebac2b4fa16be93cfb50272f4364c23bd9b` |
| Q8 PLE (separate) | Same Strata repository as Ultra | `d40e5a44c5859d1a9c215c219feb1108d212898f8f3b74565703e3147d7bbf56` |
| DFlash2 (separate) | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | `50dd263ecee4e8e8ec26c1a7c3d3b9630450305483c35cad2f4b60cb7ad3dc9d` |

- Base family: [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), Apache-2.0. Use the tokenizer published with the pinned Strata bundle.
- Engine: [mingzi206-gh/Strata](https://github.com/mingzi206-gh/Strata/tree/cd8e33cf07d7428e3ea7613bd649d695fd1a0685), upstream [Niko1221/Strata](https://github.com/Niko1221/Strata). Check the upstream MIT and third-party notices for distributions of engine code or binaries.
- Adapter deltas are applied in FP32 to the decoded Ultra copy. For 250 S8_K tensors, A is mapped in the normalized FWHT-128 basis and the merged weight is requantized; 60 BF16 tensors are rounded to BF16. This is not a merge into source BF16 followed by first-time quantization. Small deltas may be rounded away. Routed experts and non-trunk sections are untouched. The new trunk digest is `a10d0f65b45876233577f0115240b0e95a481f2f2561e54e70e3343f78cf9452`.
- No external tool calls were executed by the model in BFCL. Public results omit raw model text, prompts, and tool-call arguments.
