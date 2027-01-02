# Pi-Agent v5.1 on Windows CUDA

[中文快速开始](#中文快速开始) · [Scripts on GitHub](https://github.com/YanYunCY/qwen4-ultra-pi-agent/tree/main/scripts/v51) · [Scripts on Hugging Face](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/tree/main/scripts/v51) · [Build the optional F16 engine](STRATA-V51.md)

Use the **original main GGUF plus a separate PLE** with a Qwen4-capable llama.cpp build if you prefer a stock runtime. This guide covers the optional patched Strata route. The kit runs locally, with no account, proxy, system task or model upload. It leaves existing profiles alone.

## Get the files

Use a trusted directory that only you can write to. The kit executes the Strata tools and binaries you place there. Download `scripts/v51` together, including the Python modules. Use 64-bit Python 3.11+ and an NVIDIA driver supporting your CUDA build. The matching Windows control bundle includes Python 3.12 and NumPy.

1. From the [Pi-Agent GGUF repository](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/tree/main), take one `v5.1` main GGUF and `mmproj-Qwen4-35B-A3B-v5-BF16.gguf`. Choose [PLE-Q4 or PLE-Q8_0](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/be0314cb8e869650794a139c336a62af475ec561) separately. On the tested 32 GB system we used PLE-Q4.
2. From [Strata v0.2.49](https://github.com/Niko1221/Strata/releases/tag/v0.2.49) (recommended; `v0.2.48` / `0.1.100` also remains supported), extract `strata-control-0.1.101-windows-x86_64.zip` into `control` and `strata-q4-lite-0.1.101-windows-x86_64-cuda-cuda13.tar.gz` into `engine`. Remove any extra wrapper directory so the layout matches below.
3. Follow the [patch and build commands](STRATA-V51.md#build-and-enable) for the target GPU. Stop after `--build-info`. Place your patched `strata.exe` and matching CUDA 13 cuBLAS DLLs in `pi-f16`. The stock vision helper stays in `engine`. This project distributes source changes only.

```text
pi-kit/
  control/strata.py, python/python.exe, tools/, data/, ...
  engine/strata-vision.exe, cublas64_13.dll, cublasLt64_13.dll, ...
  pi-f16/strata.exe, cublas64_13.dll, cublasLt64_13.dll
  Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf
  Qwen4-35B-A3B-PLE-Q4.gguf
  mmproj-Qwen4-35B-A3B-v5-BF16.gguf
  qwen4-35b-a3b-dflash2.q4_0-selq4.pack    (optional)
  mtp-rt-iq4nl/                            (optional)
```

## Run

From the repository root, run each command separately and stop on error. If there are several main weights or PLEs, pass `--gguf` and `--ple` explicitly. Use a separate `--runtime` for each combination. You can also override `--control`, `--engine` (patched executable), `--vision` (helper executable), `--mmproj`, `--mtp` and `--dflash`. Keep those arguments the same across commands.

```powershell
$root = 'D:\pi-kit'
$kit = '.\scripts\v51\start.ps1'
& $kit doctor --root $root
& $kit prepare --root $root
& $kit test --root $root --report .\smoke-v51.json
& $kit test --root $root --long --reload --idle 10 --report .\long-v51.json
& $kit serve --root $root
```

If PowerShell scripts are disabled, use `& "$root\control\python\python.exe" -B -X utf8 .\scripts\v51\pi.py doctor --root $root` and substitute the action and options above. No policy change is required.

| Action | What to check |
|---|---|
| `doctor` | GPU 0, available RAM and VRAM, control revision, CUDA build and F16 marker, input layout and selected drafter. This is a preflight. |
| `prepare` | Budget one extra main GGUF plus 3 GiB. SHA-256 checks cover all ten known main files, both PLE choices and the shared BF16 projector. The script builds one selected combination in a temporary directory. It checks 84 F16 matrices byte for byte in the original, trunk and pack before promoting the directory to `pi-v51-native`. Running it again verifies an existing manifest and refuses an unrelated folder. |
| `test` | Real arithmetic, synthetic image, a structured tool call with exact arguments, a Python function signature and a reasoning answer. No generated code or tool is executed. `--long` checks three markers in over 92k input tokens. `--reload` waits for idle unload and requests another answer. `--deep` rehashes all sources and generated files. Normal startups check file sizes, timestamps, paths and the 84 matrices. |
| `serve` | Starts one local session and requires a real warm-up reply with the expected engine log before announcing readiness. Use `http://127.0.0.1:11459/v1` with model `qwen4-35b-a3b`. Choose a free `--port` if needed. Set `STRATA_API_KEY` in your environment for Bearer authentication on `/v1`. Default access is loopback without authentication. |

## Drafting

`--draft auto` picks a present DFlash2 pack first, then a prepared MTP directory, otherwise plain decoding. An incompatible selected file stops startup. `--draft none` explicitly disables speculative drafting. Compare `--draft mtp` and `--draft dflash2` in **separate** runs. Each `--report` needs a fresh filename.

**DFlash2** uses the vocabulary in `control/data` and keeps the MTP layer off. For the tested 8 GB profile, get `config.json` and `model.safetensors` from the [pinned Qwen4 DFlash2 source](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/e2d573467f835d61d460885e34eb2b0fdd52f187). Put them in a new `draft-source` directory in `$root`. Run the packer with a new output filename.

```powershell
$py = "$root\control\python\python.exe"
& $py -B "$root\control\tools\dflash2_pack.py" "$root\draft-source\model.safetensors" "$root\draft-source\config.json" "$root\qwen4-35b-a3b-dflash2.q4_0-selq4.pack" --q4_0 --q4_0-selector
& $kit test --root $root --draft dflash2
```

**MTP** can reuse an existing Strata Qwen4 runtime. To create a new one, put the [Qwen4 MTP Q8_0 sidecar](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/e1bd2361e113c6445bcacb4f1f9c8b99e46a2dda/MTP) in `$root`. Use a fresh `mtp-rt-iq4nl` directory. This conversion targets the optional draft layer only.

```powershell
$py = "$root\control\python\python.exe"
& $py -B "$root\control\tools\qwen4_mtp_rt.py" --gguf "$root\mtp-Qwen4-35B-A3B-Q8_0.gguf" --out "$root\mtp-rt-iq4nl" --experts iq4_nl
Copy-Item -LiteralPath "$root\control\data\draft_vocab.bin" -Destination "$root\mtp-rt-iq4nl\draft_vocab.bin"
& $kit test --root $root --draft mtp
```

## Memory, speed and rollback

- The default is one 98,304-token INT8 KV cache (`--kv-resident 24576` on GPUs with `<= 12 GiB` VRAM so up to 24K KV stays on-GPU while freeing VRAM for ~2× more GPU expert cache slots; `--kv-resident 0` keeps full KV on larger GPUs), automatic expert slots, pageable RAM experts and direct PLE reads. Prompt caching uses `1 / 0 / 0` for `--prompt-cache`, `--prompt-cache-every` and `--conversation-cache-mib`. A CPU vision helper loads on images and can exit after two seconds. On `0.1.101`, `--affinity p-cores --host-core sibling --aux-cpus auto` keeps expert workers on physical P-cores while moving GPU interrupts and background helper threads off those cores (try `--affinity all` on uniform non-hybrid CPUs).
- At launch, the available RAM goal ranges from 4 GiB at 24 GiB free or less to 7 GiB at 27 GiB free or more. We add 4.25 GiB for later allocations when sizing the expert tier. `--ram-target 7` explicitly requests the higher goal. The GPU reserve defaults to `640 MiB` on `<= 12 GiB` GPUs and `9%` (capped at `2,048 MiB`) on larger GPUs; `--vram-reserve` overrides it. These are sizing heuristics. More headroom can cause more file reads. Lower `--context` or `--kv-resident` to free GPU space for experts if your workload allows it.
- `--idle 300` unloads the model between requests after about five minutes. The next request reloads it. `--idle 0` keeps it loaded. `--cleanup` optionally invokes your own trusted PowerShell script with `-BoostOnce` once before launch. Omit it unless the script protects the model, vision helper and active applications. The kit itself never trims other processes.
- In a local report `passed` describes functional checks. Inspect `ram_goal_met` and `min_available_gib` separately. `decode_tps` comes from a fresh engine timing for that request. `wall_s` includes prompt processing. `expert_blob_reads` is a difference of cumulative counts. `null` means no valid baseline. `volume_read_mib` covers **all processes** on each distinct volume in runtime, PLE, projector order. Zero expert reads can coincide with PLE or other I/O. Reports omit prompts, answers, credentials and paths. Keep the local runtime manifest private because it contains paths.
- Stop with Ctrl+C. Return to your earlier launcher at any time. Keep old weights and profiles. To reclaim space, remove only the new generated runtime after checking its path. `make_profile.py`, `native_merge.py`, `prepare_strata_v5.py`, the older Windows launcher and proxy remain available for their original releases. The historical `verify_strata_compat.py` on the Hub only checks preparation.

The tested target is **v5.1 Uncensored Q4_K_M, PLE-Q4, RTX 4060 Laptop 8 GB, 32 GB RAM, Windows, patched Strata v0.2.49 (`0.1.101`)**. The 84 shared-expert matrices stay F16. Strata `--compat-bf16` rounds one separate BF16 PLE convolution to F16 in this pack. Model hashes identify files only. Other tiers, full accuracy parity, zero disk I/O, minimum RAM and a particular speed are unverified.

In a 1-hour counterbalanced ABBA stress test (`24` paired rounds, `48` full loads, `240` valid requests, `seed=42`; [`rtx4060_v51_unc_sweep.json`](../eval/speed/v51/rtx4060_v51_unc_sweep.json)) on an i9-13980HX + RTX 4060 Laptop 8 GB with `--kv-resident 24576`, `--vram-reserve 640`, and `--pool-affinity p-cores --host-core sibling --aux-cpus auto`, GPU expert slots averaged `1,187` (`14.98 GiB` RAM-resident, `0` expert disk reads, `0` errors, peak VRAM `7.07 GiB`, min free RAM `3.36 GiB`, max GPU `77.4°C`, `15.7 s` mean load). Sustained 24-round decode averaged **`82.2 tok/s`** (**`104.4`** high-effort thinking, **`95.9`** Python coding, **`68.6`** 3-way parallel tool calls `24/24`, **`59.8`** ZH chat — winning `19/24` paired rounds over default `p-cores` `80.6 tok/s`, and well ahead of `--pool-affinity all` `73.9` and 16-thread SMT `62.4`). Every round also ran a **`49,861`-token 3-needle** KV-streaming prompt (`94.3%` KV VRAM hit, **`2,168 tok/s`** median prefill, **`55.4 tok/s`** median decode, **`24/24` pass**). Elastic CPU vision (`4.76 s`) passed on the same `0.1.101` build, and a separate `--kv-resident 0` run passed 92,401-token retrieval and idle reload.

## 中文快速开始

如果希望直接运行发布原件，可以用支持 Qwen4 的 llama.cpp 加载主 GGUF 与独立 PLE。上面的脚本适用于 Windows 单卡 CUDA，需先按[补丁说明](STRATA-V51.md)编译。将 `scripts/v51` 整个目录下载到本地，按上方目录示例摆放匹配的控制器、补丁引擎、原版视觉组件、一个主文件、一份 PLE 和 BF16 视觉投影。只使用可信来源的工具和可执行文件。

在仓库根目录运行上方 [PowerShell 命令](#run)。`doctor` 检查环境。`prepare` 核验发布摘要，在新目录拆分主模型，并逐字节核对原件、主干和运行包中第 12–39 层的 84 张 F16 共享专家矩阵。预留主文件大小再加 3 GiB 的空间。多模型共存时用 `--gguf`、`--ple` 指定文件，每套搭配单独指定 `--runtime`。`--deep` 可重新计算完整摘要。

`test` 实测文字、识图、工具参数、代码输出格式和思考回答，不执行生成的代码。`--long` 检查约 9.2 万词元长文的三处检索，`--reload --idle 10` 检查空闲卸载和重新加载。`serve` 在实际生成成功后提示就绪。默认接口为 `http://127.0.0.1:11459/v1`，模型名为 `qwen4-35b-a3b`。默认仅限本机，可用环境变量 `STRATA_API_KEY` 开启 `/v1` 鉴权。按 Ctrl+C 停止后可继续使用原来的启动器。

默认自动选择 DFlash2、MTP 或普通解码，按上方 [Drafting](#drafting) 分别准备和测试。DFlash2 只用控制器内置词表，不同时加载 MTP 层。无草稿时可用 `--draft none`。默认上下文 98,304、INT8 KV；在 `<= 12 GiB` 显存显卡上默认启用 `--kv-resident 24576`（24K 以内 KV 驻留显存、超长弹性外溢）和 `--vram-reserve 640`，将 GPU 热专家槽位从 `520` 提升至 `1,200+`；在 `0.1.101` 上同时默认启用 `--host-core sibling --aux-cpus auto`，把 GPU 中断和后台辅助线程挪到超线程/空闲核，避免和物理大核抢跑；大显存卡默认 `--kv-resident 0` 全驻留显存。图像由 CPU 按需处理，默认空闲 300 秒卸载主模型。已有可信的内存清理脚本可以用 `--cleanup` 指定，启动前执行一次 `-BoostOnce`。工具本身不会清理其他程序。

内存余量目标为 4–7 GiB，另给加载后的开销预留 4.25 GiB。`--ram-target 7` 可明确要求更高余量，代价可能是增加专家回读。报告中 `passed` 代表功能检查，`ram_goal_met` 单独记录采样期间是否达到目标。`decode_tps` 是单次解码速度。`expert_blob_reads` 是本次请求增加的专家文件读取次数，`null` 表示缺少可比基数。`volume_read_mib` 包括同一卷上的其他进程，专家零回读时外置 PLE 仍可能读盘。

本次实测覆盖无审查 Q4_K_M、PLE-Q4、i9-13980HX + RTX 4060 Laptop 8 GB 与 32 GB 内存（补丁 Strata `v0.2.49 / 0.1.101`，兼容 `v0.2.48 / 0.1.100`）。另有一张独立的 BF16 PLE 卷积核经过 `--compat-bf16` 舍入为 F16。在 1 小时 24 轮 ABBA 连续压测中（`48` 次满载重载、`240` 条有效请求，`--kv-resident 24576`、`--vram-reserve 640`、`--pool-affinity p-cores --host-core sibling --aux-cpus auto`，见 [`rtx4060_v51_unc_sweep.json`](../eval/speed/v51/rtx4060_v51_unc_sweep.json)），GPU 专家槽位均值 `1,187`（`14.98 GiB` 专家全常驻内存、`0` 次读盘、`0` 报错、峰值显存 `7.07 GiB`、最低剩余内存 `3.36 GiB`、最高温度 `77.4°C`），24 轮持续均速 **`82.2 tok/s`**（深度思考 **`104.4`**、Python 代码 **`95.9`**、三路并行工具 **`68.6`** `24/24`、中文 **`59.8`**；24 轮中 `19` 轮胜过默认 `p-cores` 的 `80.6 tok/s`，远高于 `all` 的 `73.9` 和 16 超线程的 `62.4`），且每轮附带的 **`49,861` token 三针长文**（KV 显存命中 `94.3%`）全部 **`24/24`** 通过（中位 Prefill **`2,168 tok/s`**、Decode **`55.4 tok/s`**）。同版 CPU 视觉编码（`4.76 s`）与独立 92,401 词元长文检索及空闲重载均通过。尚未验证所有量化档和完整跑分一致性。旧版脚本和测速保留供历史版本使用。
