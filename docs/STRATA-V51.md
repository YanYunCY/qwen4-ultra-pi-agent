# Pi-Agent v5.1 GGUF on Strata CUDA

[简体中文](#中文说明) · [Source patch](../scripts/strata-v0.2.48-qwen4-f16.patch) · [Strata v0.2.49 commit](https://github.com/Niko1221/Strata/tree/d23d8a368d0d28f4b7c5f16b5e7a63feb1ed6bd8) · [Strata v0.2.48 commit](https://github.com/Niko1221/Strata/tree/0ad1f3d24c201765f14a0946cff9b4547b2c0daf)

**For an unmodified runtime, use a Qwen4-capable llama.cpp build with the released main GGUF and an external PLE GGUF.** The optional patch below belongs to Pi-Agent. It applies cleanly to Strata `v0.2.49` (engine `0.1.101`, recommended) and `v0.2.48` (engine `0.1.100`), Windows CUDA, Qwen4 `q4_lite`, one GPU. The model files are unchanged.

[Windows v5.1 toolkit](DEPLOY-V51.md) · [中文快速开始](DEPLOY-V51.md#中文快速开始) · [Scripts](../scripts/v51/)

## What failed

On an RTX 4060 Laptop 8 GB, stock Strata engines 0.1.79 and 0.1.100 failed DFlash2 warm-up on v5.1 Uncensored Q4_K_M. The log reported `blk.12.ffn_gate_shexp.weight is not served natively` even with `--native`. A successful health check alone can miss this error. Check the window log and generate a real reply.

The 28 layers numbered 12 through 39 each have three shared-expert projections in FP16. The original pack contains all 84. The patch uses those weights for prompt processing and CUDA verification, with FP32 accumulation for the verification projections. It preserves the existing scalar gate. It requires all three projections in the expected layout and an explicit opt-in. Requantizing those weights to Q8_0 changes the target model. The released score tables do not cover that workaround.

## Build and enable

Use a fresh source checkout and a separate engine directory. The example targets the tested SM 8.9 GPU. It requires a Visual Studio 2022 x64 developer prompt with CUDA 13, CMake, Ninja and Git on `PATH`. The test build used CUDA 13.3. Keep the existing installation and profile for rollback.

```powershell
git clone --branch v0.2.49 --depth 1 https://github.com/Niko1221/Strata.git Strata-pi
Set-Location Strata-pi
git rev-parse HEAD
# Expected d23d8a368d0d28f4b7c5f16b5e7a63feb1ed6bd8 (or 0ad1f3d24c201765f14a0946cff9b4547b2c0daf for v0.2.48)
$patch = 'C:\path\to\strata-v0.2.48-qwen4-f16.patch'
git apply --check $patch
git apply $patch
cmake -S engine -B build-pi -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_NATIVE_EXPERTS=ON -DSTRATA_PORTABLE=ON -DSTRATA_GEOMETRY=q4_lite -DSTRATA_WINDOW_MAX_T=128 -DCMAKE_CUDA_ARCHITECTURES=89-real
cmake --build build-pi --target strata -j 6
.\build-pi\strata.exe --geometry
.\build-pi\strata.exe --build-info
```

The executable needs the matching CUDA 13 cuBLAS and cuBLASLt DLLs on its search path. For the v5.1 Uncensored Q4_K_M layout tested here, prepare a **fresh** trunk and pack from the release file using the v0.2.49 (or v0.2.48) tools. Keep the PLE, vision encoder and draft files separate.

```powershell
$gguf = 'D:\models\Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf'
$dir = 'D:\models\pi-v51-native'
New-Item -ItemType Directory -Path $dir
python terminal/tools/qwen4_split_gguf.py --gguf $gguf --out "$dir\trunk40.gguf"
python terminal/tools/iq_pack.py --gguf "$dir\trunk40.gguf" --out "$dir\pack" --compat-bf16
```

In a copy of a working Qwen4 Strata profile, set `exe` to the new `strata.exe`, `--native` to `trunk40.gguf`, `--pack` to the new `pack` directory and `tokenizer` to `pack/tokenizer`. Merge `"STRATA_PI_F16_SHARED": "1"` into the profile's existing `env` object. A previously converted Q8 pack cannot recover the original FP16 values. Revert by restoring the previous executable, pack, trunk and profile as a set.

For DFlash2 the tested profile used `--draft dflash2 --draft-fallback none --draft-tap block-input --spec 6 --spec-min-p 0.5`. The `--mtp` directory supplies the vocabulary in this configuration. The engine log confirms that the MTP layer stays unloaded. Test MTP separately. Avoid feeding Strata `.pack` files to llama.cpp, which needs its own compatible GGUF drafter.

## Verification and limits

- Windows, RTX 4060 Laptop 8 GB, 32 GB RAM, PLE-Q4, CPU BF16 image encoder, INT8 KV, one session, 98,304-token context. The 84 packed FP16 matrices matched the release bytes. On synthetic input rows, 84 matrices × 13 widths gave a worst relative L2 error below `1.8e-7` against a CPU FP64 projection reference. This checks the projection kernels only.
- DFlash2 captured windows 1–8. A local image with colored shapes and text, a tool-call request, code generation, reasoning and retrieval of three markers from 92,401 input tokens passed. The upstream Q8 hyper-connection diagnostic also reported a width-9 difference on this GPU. The DFlash2 run used windows up to 8. Full-model bitwise parity and full benchmark accuracy have not been established.
- The prompt cache settings were `--prompt-cache 1 --prompt-cache-every 0 --conversation-cache-mib 0`. Expert and PLE file reads can still occur. Available RAM dipped below 4 GiB. Earlier v5 throughput figures do not establish v5.1 performance.
- A separate test of the original v5.1 Uncensored Q4_K_M with PLE-Q4 on llama.cpp `b13595` (`3f463db4e`) generated the requested 1–20 sequence in ordinary mode, `draft-mtp` with [Q4_0 MTP](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF/blob/3491e7cd686ae33d406931faf76db98fc6cb9c06/mtp-Qwen4-35B-A3B-Q4_0.gguf), and `draft-dflash2` with [Q8_0 DFlash2](https://huggingface.co/foobarbif/Qwen4-35B-A3B-DFlash2-GGUF/blob/9048793dac6ff16e3c13f22f702653f5bb312bd2/dflash2-Qwen4-35B-A3B-Q8_0.gguf). This was a short compatibility check.
- No coverage is claimed for other quantizations, multi-GPU, other backends, simultaneous loop adapters, or other Strata releases. The general component and compatibility notes above do not alter the published results for the original files.

## 中文说明

**直接使用发布原件时，推荐支持 Qwen4 的 llama.cpp，主文件搭配外置 PLE。** 本项目另提供适用于 Strata `v0.2.49 (0.1.101)`（推荐）与 `v0.2.48 (0.1.100)` 的可选 CUDA 源码补丁。原版引擎 0.1.79 和 0.1.100 在 RTX 4060 Laptop 上使用无审查 Q4_K_M 时，DFlash2 预热会在第 12 层报错。即使健康检查成功，也要查看窗口预热日志并实际生成一次回答。

补丁直接读取第 12–39 层的 84 张 F16 共享专家矩阵，覆盖提示预填充和验证。上方命令在独立目录编译，示例针对 SM 8.9。请从发布原件重新拆分，保留原来的 PLE、视觉和草稿组件。在配置副本中修改 `exe`、`--native`、`--pack`、`tokenizer`，并在 `env` 里加入 `"STRATA_PI_F16_SHARED": "1"`。如需回退，恢复原来的引擎、配置和配套文件。使用已重压为 Q8 的副本无法恢复 F16 原值。

实测 84 张矩阵与原件逐字节一致，DFlash2 的 1–8 词元窗口、识图、工具参数、代码生成、思考及 92,401 词元三处检索通过。上游另有 Q8 超连接在宽度 9 的自检差异。未在补丁版复跑完整能力评测。旧版速度、整机零读盘和固定内存余量均不作保证。本次只验证了 Windows 单卡 CUDA 的无审查 Q4_K_M。

`--draft-fallback none` 下 DFlash2 只从 MTP 目录读取草稿词表。MTP 层没有同时加载。另用 llama.cpp 的独立 GGUF 草稿分别验证过 MTP 和 DFlash2，两种模式都能生成正确的短数列。

The patch includes changes to Strata under its [MIT license](../scripts/strata-v0.2.48-LICENSE.txt).
