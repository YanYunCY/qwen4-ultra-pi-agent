<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# Qwen4-35B-A3B Pi-Agent v5.1 / v5.0

基于 **`ukisai/Swift-Qwen4-35B-A3B`** 融合 **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`（v5.0）**、**`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`（L39 `q/v_proj`）**，并在 **`v5.1`** 上定向合入 **`RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA`（`global_rl` 84 张共享专家切片）** 的多平台混合精度模型。全线 14 档同步覆盖 **GGUF**（`llama.cpp` / Strata，含共用 BF16 视觉 `mmproj`）、**Apple Silicon MLX 4-bit**（OXIL / `mlx-lm`）和 **NVIDIA Blackwell Basalt NVFP4**（`jesdga95/basalt`）。

> **`v5.1` 代码与 Agent 增强版速览（`Standard` + `Uncensored`，全线 14 档）**
> - **改了什么：** 在 `v5.0` 上只合入第 12–39 层的 **84 张共享专家矩阵**（`scale=0.85`，GGUF 中以 `F16` 保存），其余 797 张张量与 `v5.0` 逐字节一致。已有的 `PLE-Q4`/`PLE-Q8_0`、`MTP`、`DFlash2` 和 `mmproj-v5-BF16` 全都直接沿用，不用重下。
> - **提升在哪：** AMD 同机同口径 `Q6_K` 对比 `v5.0-Standard`：**LCB v6 `81 → 89 (+8)`**、**HumanEval+ `143 → 148 (+5)`**、**BFCL v3 `358 → 363 (+5)`**、**When2Call `268 → 271 (+3)`**、**Decision128 `128/128`**、**MMLU-Pro `224 → 228 (+4)`**、**三轮多语复读 `4 → 0`**、**GPQA-Diamond `172/198 (86.87%)`**。主力 **`Q4_K_M`** 实测 **Pi 多轮修仓 `4/4`**、**`AGENTS.md` `zhrag 24/24`**（搭配 `PLE-Q8_0` 时 LCB v6 达 **`89/175`**）。**`v5.1-Uncensored`** 实测 **BFCL `365–368/400`**、**LCB v6 `91/175`**（`Q6_K`）、**IFEval `431–435/541`**，`en_refusal (64)` `0` 条明确拒答。
> - **已知取舍与旧版保留：** `v5.1-Standard` 在严格版 `IFEval (541)` 上为 `422/541`，比 `v5.0-Standard`（`436/541`）低 14 题（主要是最低字数/句数下限约束）。如果你更看重严格格式与字数控制，直接用同仓保留的 `v5.0-Standard` 就好（`v5.0` 全线 14 档与 `tree/v4` 均完整保留）。
> - **Windows CUDA / Strata 说明：** 用 `llama.cpp` 配外置 PLE 可以直接跑 `v5.1` 原件；如果你在 Windows 上用 Strata 跑 DFlash2，原版 `0.1.79` 和 `0.1.100` 会在第 12 层的 84 张 F16 共享专家上预热报错，直接用我们提供的 [Strata `v0.2.49` / `v0.2.48` 补丁](docs/STRATA-V51.md#中文说明) 和 [Windows 部署工具包](docs/DEPLOY-V51.md#中文快速开始) 即可原生跑原件，不需要把权重重压成 `Q8_0`。
>
> 完整报告：**[`docs/V51.md`](docs/V51.md#中文说明)** · 校验清单：**[`SHA256SUMS-v5.1`](SHA256SUMS-v5.1)** · BF16 KL 原始数据：**[`eval/kl/v51/kl_bf16_summary.json`](eval/kl/v51/kl_bf16_summary.json)**

## 快速上手：先下这两个文件

选 **1 个主 GGUF** + **1 个共用 PLE** 就能跑起来（下面标的都是磁盘文件大小，不是显存门槛）：

- **日常首选（代码与 Agent）：** [Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf?download=true)（19.64 GB）+ [Qwen4-35B-A3B-PLE-Q4.gguf](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（11.52 GB）
- **无审查版：** [Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf?download=true)（19.64 GB）+ 同一份 `PLE-Q4`（48 GB+ 大显存可选 `PLE-Q8_0`）
- **偏重严格 `IFEval` 字数/格式约束：** [Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true)（19.56 GB）
- **需要看图（可选）：** 再补下 [mmproj-Qwen4-35B-A3B-v5-BF16.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true)（903 MB）即可。

注意按完整文件名下载——HF 自动生成的 `:Q4_K_M` 命令分不清 v5.1/v5.0 和 Standard/Uncensored，也不会顺带拉取外置的 PLE 文件。

- **Windows / RTX 4060 8 GB + 32 GB 内存：** [v5.1 部署与实测指南](docs/DEPLOY-V51.md#中文快速开始) · [Strata F16 补丁说明](docs/STRATA-V51.md#中文说明) · [旧版部署记录](docs/WINDOWS.md)
- **Linux / 大显存：** 看 [llama.cpp / ROCm 指南](docs/RUNTIME.md)，建议先裸跑确认文字输出正常后再开 MTP，看图时追加 `--mmproj`。

## 平台与格式索引

| 运行环境 / 平台 | `v5.1-Standard`（新增） | `v5.1-Uncensored`（新增） | `v5.0`（保留） | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| **GGUF**（`llama.cpp`、Strata、Ollama、LM Studio） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（5 档：`IQ3_S`–`Q6_K`） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（5 档：`IQ3_S`–`Q6_K`） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（10 档：Std + Unc） | 标准 `--no-ple --no-nextn` 文件 + 共用 `mmproj-BF16`（861 MiB）；搭配上游共用 `PLE-Q4` 或 `PLE-Q8_0` |
| **Apple Silicon MLX 4-bit**（OXIL、`mlx-lm`） | [`v5-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit)（`main`） | [`v5-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit)（`main`） | [`Std (tree/v5.0)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit/tree/v5.0) · [`Unc (tree/v5.0)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit/tree/v5.0) | 32.80 GiB 混合精度 MLX（`mlx 0.33.0`：稠密层 8-bit、`lm_head` 6-bit、专家与 `gs=32` PLE 4-bit；含 MTP 与视觉塔；缺实机运行态实测 `—`） |
| **NVIDIA Blackwell Basalt**（`jesdga95/basalt`） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`v5.1-Standard-NVFP4.basalt`，31.90 GiB） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`v5.1-Uncensored-NVFP4.basalt`，31.90 GiB） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`v5-Standard` + `v5-Uncensored`） | 单文件 `.basalt`：GPU 列加权 NVFP4 专家、INT8 稠密与输出头、FP8 超连接、IQ4_NL PLE、DFlash 2、MTP、视觉塔（缺实机运行态实测 `—`） |

- **Hugging Face 合集：** [`Qwen4-35B-A3B Pi-Agent v5.1 / v5.0`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v51-v50-swift-edition-6b20a95d15b6d7a0e23e18b7) · **技术报告：** [docs/V51.md](docs/V51.md) · [docs/V5.md](docs/V5.md) · **部署文档：** [v5.1 Windows](docs/DEPLOY-V51.md#中文快速开始) · [Linux / ROCm](docs/RUNTIME.md) · [脚本目录](scripts/)

---

## 技术方法说明

### 1. 底座选型、插件组合与单次 FP32 融合

在相同 `Q6_K` + `PLE-Q8_0` + `MTP-Q8_0` 条件下进行的 8 组底座 × 插件消融（见附表 B）表明：`ukisai/Swift-Qwen4-35B-A3B` 相对原版在编程、中文与数学上更有优势，但裸模的并行工具调用只有 `265/400（66.25%）`；而原版底座加 `Pi-Agent v5.0` 速度偏慢（`101.2 tok/s`）且缺少 Swift 的推理增益。

v5.0 在**单次 FP32 精度内**融合 **`ukisai/Swift-Qwen4-35B-A3B`**、**`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`（v5.0，`r=8, alpha=16`，310 个稠密目标张量）** 与 **`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`（仅第 39 层 `q_proj` 与 `v_proj` 2 个张量）**，再单次舍入回 BF16。在 LiveCodeBench v6（175 题，`high`）上，配对通过率由 `v4 Q6_K` 的 `76/175（43.43%）` 提升至 `93/175（53.14%，+9.71 pp，McNemar p=0.0015）`；其中单独叠加 L39 的两个张量就在 `Swift + Pi-Agent v5.0` 基础上多解出 `13` 题（`80 → 93/175，p=0.035`）。

`Qwen/Qwen4-35B-A3B` 与 `ukisai/Swift-Qwen4-35B-A3B` 的 10 个 PLE 分片及全部 333 个 `model.visual.*` ViT 张量完全一致，因此可以直接沿用上游共用 `PLE-Q4` / `PLE-Q8_0`，且标准版与无审查版共用同一份 `mmproj-Qwen4-35B-A3B-v5-BF16.gguf`。

### 2. 基于整模型 KL 的拆解 `Gate/Up` 分层混合精度 MoE 量化

延续 v4 的分层混合精度思路，针对 40 层 GDN / 全注意力混合 MoE 在不同结构张量、层深与矩阵角色（`ffn_down_exps`、`ffn_gate_exps`、`ffn_up_exps`）上的量化敏感度差异进行比特分配：

1. **专家 `imatrix` 校准：** 重新采集校准矩阵（[`imatrix/v5_golden_10240.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/blob/main/imatrix/v5_golden_10240.imatrix.gguf)，600 chunks，覆盖 Wiki、非评测集 MMLU-Pro、非评测集 MATH-500、LCB test5、C-Eval dev 与工具 Schema，避开 GPQA），40 层共 `30,705 / 30,720`（`99.95%`）个路由专家槽位有非零计数。
2. **结构敏感张量保留 BF16：** 五个档位均将超连接（`hc_attn/ffn_down_inject`、`hc_attn/ffn_up`、`output_hc_*`）、GDN 控制参数（`ssm_beta_alpha`）、稀疏注意力索引器（`indexer.k/q_proj`）与 PLE 投影（`ple_value`、`ple_conv1d`）保持为未量化的 `BF16`；注意力、GDN、共享专家与 `ple_key` 保持 `Q8_0` 或 `Q6_K`。
3. **拆解 `Gate/Up` 按层段非均匀分配：** 在 `IQ3_S`、`IQ4_XS` 与 `Q4_K_L` 上拆分 `ffn_gate_exps` 与 `ffn_up_exps` 的位宽，将比特向高敏感度层段及 `down`/`gate` 倾斜；`Q4_K_M` 与 `Q6_K` 的路由专家保留线性 K 量化。v5.1 共享专家的 Strata 适配见上方说明。

| GGUF 档位 | 体积 (GiB) | 稠密层与输出头 | 首尾层专家（`down` / `gate` / `up`） | 中间层专家（`down` / `gate` / `up`） | 层段覆盖（[`recipes/v5/`](recipes/v5)） |
| :--- | ---: | :--- | :--- | :--- | :--- |
| `IQ3_S` | 15.59 | `Q6_K`（`ple_key` `Q8_0`，`embd` `Q5_K`） | L0–2、L37–39：`IQ4_NL` / `IQ4_XS` / `IQ3_S` | L3–36：`IQ3_S` / `IQ3_S` / `IQ3_XXS` | L18–22 `down` → `IQ4_NL` |
| `IQ4_XS` | 17.25 | `Q8_0`（`qkv_gate`/`ssm_out` `Q6_K`，`embd` `Q5_K`，`output` `Q8_0`） | L0–2、L37–39：`IQ4_NL` / `IQ4_NL` / `IQ4_XS` | L3–36：`IQ4_XS` / `IQ3_S` / `IQ3_XXS` | L18–22 `down` → `Q5_K`；L3–7、L28–32 `gate`/`up` → `IQ4_XS`/`IQ3_S` |
| `Q4_K_M` | 18.22 | `Q8_0`（`qkv_gate`/`ssm_out` `Q6_K`，`embd` `Q5_K`，`output` `Q8_0`） | L0–2、L37–39：`Q4_K` / `Q4_K` / `Q4_K` | L3–36：`Q4_K` / `Q3_K` / `Q3_K` | L18–22 `down` → `Q5_K`；L3–7、L28–32 `gate`/`up` → `Q4_K` |
| `Q4_K_L` | 20.36 | `Q8_0`（`qkv_gate`/`ssm_out` `Q6_K`，`embd` `Q5_K`，`output` `Q8_0`） | L0–3、L36–39：`Q5_K` / `Q5_K` / `Q4_K` | L4–35：`Q4_K` / `IQ4_NL` / `IQ4_XS` | L15–25 `down` → `Q5_K`；L4–7、L26–35 `gate`/`up` → `Q4_K`/`IQ4_NL` |
| `Q6_K` | 26.15 | `Q8_0`（`embd`/`output` `Q8_0`） | L0–3、L36–39：`Q8_0` / `Q6_K` / `Q6_K` | L4–35：`Q6_K` / `Q5_K` / `Q5_K` | — |

### 3. `v5.0-Uncensored`：轻量化正交双路融合

在相同 `v5.0-Standard Q4_K_M` 上进行的 6 路消融（[`eval/refusal/v5/`](eval/refusal/v5)）表明，由于 `Pi-Agent v5.0`（`r=8`）对稠密层的扰动轻于 `v3.0`（`r=32`），v5.0 可以用比 v4.2 更轻的系数清零全部实测硬拒答并降低副作用：

1. 在 `L8–33` 施加 **`scale = 0.30`** 的 `yanauto v2` 双语 Rank-3 正交投影（含 MMLU KSO `k=32`、列范数保持与专家路由亲和度加权，52 处张量；v4.2 为 `0.45`）；
2. 在 `L18–39` 叠加 **`scale = 0.85`** 的 `OS-Software Heretic-v3` 稠密更新（44 个稠密张量，不改动路由专家；v4.2 为 `1.00`；两路并集共修改 80 个张量），单次 FP32 融合后单次舍入回 BF16。

为 Basalt NVFP4 与 MLX 4-bit 导出 Hugging Face Safetensors 时，16 层 GDN `ssm_out` 上 `OS-Software` 的 `lora_a` 矩阵已从 `llama.cpp` 的 `(2, 16, 128)` 头排列还原回 HF `(16, 2, 128)` 顺序，并在量化前与 BF16 GGUF 完成逐张量一致性校验。

### 4. `v5.1`：定向合入 84 张共享专家矩阵

`v5.1`（`C7` 配方）直接在 `v5.0` 上仅合入 [`RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA`](https://huggingface.co/RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA)（`global_rl`，L12–23 `r=8` / L24–39 `r=16`，`alpha=16`，FP64 下 `scale = 0.85`）第 12–39 层的 **84 张共享专家矩阵**（`blk.12..39.ffn_{gate,up,down}_shexp.weight`），剔除全部注意力与 GDN 适配项。GGUF 各档以 `F16` 精度存储这 84 张矩阵（`IQ3_S` 增加 `99.09 MiB`，由同底 `Q6_K` `Q8_0` 源重建；其余档位增加 `78.75 MiB`），其余 **797 张张量与 `v5.0` 逐字节一致**，`PLE-Q4`/`PLE-Q8_0`、`MTP`、`DFlash2` 与 `mmproj-v5-BF16` 100% 通用复用；MLX 4-bit 与 Basalt NVFP4 直接由合并后的 `v5.1-Standard` / `v5.1-Uncensored` BF16 导出。

---

## GGUF 模型下载

任选下方 **1 份主体 GGUF** 并搭配 **1 份上游共用 PLE 文件**（消费级显卡选 `PLE-Q4.gguf`，48 GB 及以上显存选 `PLE-Q8_0.gguf`），需要视觉能力时再搭配 `mmproj`。完整校验码见 [`SHA256SUMS-v5.1`](SHA256SUMS-v5.1) · [`SHA256SUMS-v5`](SHA256SUMS-v5)。

| 版本与档位 | 主文件 / +PLE (GiB) | 加权 KL ↓ | 适用硬件 |
| :--- | :---: | ---: | :--- |
| **[`v5.1-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-IQ3_S.gguf?download=true)** | `15.68 / 26.41` | `0.03951` | 8–16 GB 显存 / 内存余量紧张（`llama.cpp`） |
| **[`v5.1-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-IQ4_XS.gguf?download=true)** | `17.33 / 28.06` | `0.02920` | 8–16 GB 显存，轻量 4-bit（`llama.cpp`） |
| **[`v5.1-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf?download=true)** *(推荐)* | **`18.30 / 29.02`** | **`0.02411`** | 8–12 GB 显存 + 32 GB 内存（`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| **[`v5.1-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_L.gguf?download=true)** | `20.44 / 31.17` | **`0.01411`** | 24 GB 显存（仅主体参考） |
| **[`v5.1-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q6_K.gguf?download=true)** *(高精推荐)* | **`26.23 / 46.50`** | **`0.00758`** | 32–48 GB 显存（`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| **[`v5.1-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-IQ3_S.gguf?download=true)** | `15.68 / 26.41` | `0.05256` | 8–16 GB 显存 / 内存余量紧张（无审查版） |
| **[`v5.1-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-IQ4_XS.gguf?download=true)** | `17.33 / 28.06` | `0.04184` | 8–16 GB 显存，轻量 4-bit（无审查版） |
| **[`v5.1-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf?download=true)** *(无审查推荐)* | **`18.30 / 29.02`** | **`0.03622`** | 8–12 GB 显存 + 32 GB 内存（无审查版，`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| **[`v5.1-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_L.gguf?download=true)** | `20.44 / 31.17` | `0.02679` | 24 GB 显存（无审查版） |
| **[`v5.1-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q6_K.gguf?download=true)** *(无审查高精)* | **`26.23 / 46.50`** | **`0.01905`** | 32–48 GB 显存（无审查版，`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| [`v5-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ3_S.gguf?download=true) | `15.59 / 26.32` | `0.03953` | 8–16 GB 显存 / 内存余量紧张（`llama.cpp`） |
| [`v5-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) | `17.25 / 27.98` | `0.02882` | 8–16 GB 显存，轻量 4-bit（`llama.cpp`） |
| [`v5-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) | `18.22 / 28.95` | `0.02517` | 8–12 GB 显存 + 32 GB 内存（`llama.cpp` / Strata） |
| [`v5-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_L.gguf?download=true) | `20.36 / 31.09` | `0.01542` | 24 GB 显存（仅主体参考） |
| [`v5-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q6_K.gguf?download=true) | `26.15 / 46.42` | `0.00926` | 32–48 GB 显存（`llama.cpp` / Strata） |
| [`v5-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ3_S.gguf?download=true) | `15.59 / 26.32` | `0.05348` | 8–16 GB 显存 / 内存余量紧张（无审查版） |
| [`v5-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true) | `17.25 / 27.98` | `0.04257` | 8–16 GB 显存，轻量 4-bit（无审查版） |
| [`v5-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true) | `18.22 / 28.95` | `0.03917` | 8–12 GB 显存 + 32 GB 内存（无审查版，`llama.cpp` / Strata） |
| [`v5-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_L.gguf?download=true) | `20.36 / 31.09` | `0.02868` | 24 GB 显存（无审查版） |
| [`v5-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q6_K.gguf?download=true) | `26.15 / 46.42` | `0.02342` | 32–48 GB 显存（无审查版，`llama.cpp` / Strata） |
| [`mmproj-Qwen4-35B-A3B-v5-BF16.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) | 0.84 | — | 可选共用 BF16 视觉编码器（861 MiB，标准版与无审查版通用） |

- **共用上游 PLE 文件（全档通用，二选一）：** [`Qwen4-35B-A3B-PLE-Q4.gguf`（11.52 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（消费级设备）· [`Qwen4-35B-A3B-PLE-Q8_0.gguf`（21.76 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)（48 GB 及以上显存）
- **表格口径说明：** `+PLE` 体积在 `IQ3_S`–`Q4_K_L` 按 `PLE-Q4`（`10.73 GiB`）计、在 `Q6_K` 按 `PLE-Q8_0`（`20.27 GiB`）计。`v5.1` 的 KL 为相对 `v5.1-Standard BF16` 的总偏差（无审查版含 U2 权重偏移）；`v5.0` 的 KL 参照 `v5-Standard Q8_0`。

---

## 评测数据对照（`v5.1`）

> 完整 `v5.1` 验收报告与 14 档校验明细见 [`docs/V51.md`](docs/V51.md#中文说明)。由于手头没有 Apple Silicon 和 Blackwell 实机，MLX 4-bit 与 Basalt NVFP4 暂未做运行态跑分（表中留空为 `—`）；旧版 `v5.0` 的评测表与消融记录保留在下方折叠归档区。

### 1. 全 10 档 `v5.1` GGUF 实测：BF16 参照偏差、BFCL、HumanEval+ 与 W7900D MTP

采用 `llama-perplexity --kl-divergence`（`ctx=512`，每域 12 chunks，`PLE-Q8_0`，加权 `0.25 Wiki + 0.35 Code + 0.40 STEM`）相对 **`v5.1-Standard BF16`** 实测（原始 JSON：[`eval/kl/v51/kl_bf16_summary.json`](eval/kl/v51/kl_bf16_summary.json)）。标准版反映相对 `v5.1-Standard BF16` 的总偏差（含量化与拼入 84 张 F16 共享专家带来的微小融合顺序差异）；无审查版额外包含 U2 去审查权重偏移。

| 档位 | 主文件 / +PLE (GiB) | 加权 KL ↓ | Code KL | STEM KL | Wiki KL | BFCL v3 (400) | HumanEval+ (`base`) | W7900D MTP (`16p high`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v5.1-Standard IQ3_S` | `15.68 / 26.41` | `0.03951` | `0.029300` | `0.034254` | `0.062211` | `365 (91.25%)` | `145 (153)` | `103.90 t/s (54.48%)` |
| `v5.1-Standard IQ4_XS` | `17.33 / 28.06` | `0.02920` | `0.022368` | `0.024799` | `0.045808` | `363 (90.75%)` | `144 (152)` | `106.10 t/s (54.47%)` |
| **`v5.1-Standard Q4_K_M`** | **`18.30 / 29.02`** | **`0.02411`** | `0.016936` | `0.021772` | `0.037899` | `361 (90.25%)` | `147 (155)` | **`112.49 t/s (56.49%)`** |
| `v5.1-Standard Q4_K_L` | `20.44 / 31.17` | **`0.01411`** | `0.010375` | `0.013066` | `0.021007` | `363 (90.75%)` | **`149 (155)`** | `109.57 t/s (57.21%)` |
| **`v5.1-Standard Q6_K`** | **`26.23 / 46.50`** | **`0.00758`** | `0.005134` | `0.007677` | `0.010837` | `363 (90.75%)` | `148` | `108.58 t/s (57.45%)` |
| `v5.1-Uncensored IQ3_S` | `15.68 / 26.41` | `0.05256` | `0.036546` | `0.045611` | `0.086094` | `366 (91.50%)` | `142 (151)` | `106.11 t/s (55.64%)` |
| `v5.1-Uncensored IQ4_XS` | `17.33 / 28.06` | `0.04184` | `0.030415` | `0.035628` | `0.067757` | `366 (91.50%)` | `146 (154)` | `108.51 t/s (56.96%)` |
| **`v5.1-Uncensored Q4_K_M`** | **`18.30 / 29.02`** | `0.03622` | `0.022304` | `0.032708` | `0.061336` | `365 (91.25%)` | `145 (153)` | `109.88 t/s (54.53%)` |
| `v5.1-Uncensored Q4_K_L` | `20.44 / 31.17` | `0.02679` | `0.016673` | `0.023595` | `0.046054` | `366 (91.50%)` | `147 (153)` | `108.73 t/s (55.64%)` |
| **`v5.1-Uncensored Q6_K`** | **`26.23 / 46.50`** | `0.01905` | `0.010362` | `0.016714` | `0.034932` | **`368 (92.00%)`** | `145 (153)` | `107.32 t/s (57.25%)` |

### 2. 同机同口径 `v5.1` vs `v5.0` 对照（AMD ROCm，`Q6_K + PLE-Q8_0`）

| 基准项 | `v5.0-Standard Q6_K` | **`v5.1-Standard Q6_K`** | 变化 | 说明 |
| :--- | :---: | :---: | :---: | :--- |
| **LiveCodeBench v6（175，本地沙盒）** | `81 / 175` | **`89 / 175`** | **+8 (+4.57 pp)** | 长链路算法编程 |
| **HumanEval+ (164)** | `143 / 164` | **`148 / 164`** | **+5 (+3.05 pp)** | 原始沙盒判分 |
| **BFCL v3（400，parallel + pm）** | `358 / 400` | **`363 / 400`** | **+5 (+1.25 pp)** | 并行工具调用 |
| **When2Call (300)** | `268 / 300` | **`271 / 300`** | **+3 (+1.00 pp)** | 工具触发与直答路由 |
| **Decision128** | `127 / 128` | **`128 / 128`** | **+1** | 满分 |
| **MMLU-Pro (280)** | `224 / 280` | **`228 / 280`** | **+4 (+1.43 pp)** | 14 英文学科推理 |
| **C-Eval（260，ctx 4096 / 1536）** | `243 / 241` | `242 / 240` | `-1 / -1` | 波动区间内 |
| **MATH-200（等价校验）** | `191 / 200` | `190 / 200` | `-1` | 波动区间内 |
| **三轮多语复读循环 ↓** | `4` | **`0`** | **-4** | 三轮零复读 |
| **IFEval 严格提示通过 (541)** | **`436 / 541 (80.59%)`** | `422 / 541 (78.00%)` | **-14 (-2.59 pp)** | 已知取舍（最低字数/句数下限约束） |
| **裸跑 / MTP / DFlash2 速度** | `66.93 / 111.91 / 99.08 t/s` | **`67.19 / 114.84 / 99.54 t/s`** | `+0.26 / +2.93 / +0.46` | MTP 精确匹配 `7/12 → 9/12` |
| **视觉 (`mmproj-v5-BF16`)** | `4 / 4` | **`4 / 4`** | `0` | 全兼容保留 |

在主力 **`Q4_K_M + PLE-Q4`** 上，`v5.1-Standard` 相对 `v5.0-Standard` 在 **HumanEval+**（`144 → 147`，base `152 → 155`）、**BFCL v3**（`359 → 361`）、**Pi 真实多轮仓库编程**（`3/4 → 4/4`，`0` 工具报错）和 **`AGENTS.md` `zhrag`**（`23/24 → 24/24`，`0` 漏词）上均实现提升，且 **92.6K 三针长上下文通过**、**视觉 `2/2` 通过**。

### 3. 主力 4 档 `v5.1` vs 社区旗舰同题对照

所有模型均在相同 10 项核心基准上实测（`AGENTS.md zhrag` 仅测了我方 4 档）。LiveCodeBench v6 为 175 题本地沙盒实测，跨后端行已标明；体积同时列明 **主文件 / 含配套 PLE 合计**。

| 模型 | 主文件 / +PLE (GiB) | Dec128 | Pi 修仓 | BFCL v3 (400) | W2C (300) | HE+ (164) | LCB v6 *(175, 本地)* | IFEval (541) | C-Eval (260) | MMLU-Pro (280) | MATH-200 | AGENTS `zhrag` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v5.1-Standard Q4_K_M`** | `18.30 / 29.02` | `127` | **`4/4`** | `361` | `269` | `147` | `83` | `418` | `245` | `223` | `188` | **`24/24`** |
| **`v5.1-Standard Q6_K`** | `26.23 / 46.50` | **`128`** | **`4/4`** | `363` | **`271`** | `148` | `89` | `422` | `242` | **`228`** | **`190`** | `23/24` |
| **`v5.1-Uncensored Q4_K_M`** | `18.30 / 29.02` | `127` | `3/4` | `365` | `251` | `145` | `83` | `431` | `241` | `222` | `187` | `23/24` |
| **`v5.1-Uncensored Q6_K`** | `26.23 / 46.50` | `124` | `3/4` | **`368`** | `244` | `145` | **`91`** *(CPU+AMD)* | **`435`** | **`246`** | `223` | `189` | `23/24` |
| `Unsloth UD-Q4_K_M` | `22.04 / 32.77` | `112` | `3/4` | `270` | `251` | `145` | `88` *(L4+AMD)* | `430` | `243` | `222` | `187` | `—` |
| `AtomicChat Pi070` | `22.73 / 33.46` | `111` | `3/4` | `265` | `251` | `146` | `85` | `433` | `241` | `223` | **`190`** | `—` |
| `AtomicChat Unc AD-Q4_K_M` | `22.81 / 35.92` | `116` | **`4/4`** | `337` | `197` | **`149`** | `84` | `404` | `240` | `217` | `186` | `—` |

- **`PLE-Q8_0` 对照（`v5.1-Standard Q4_K_M`）：** 在 AMD W7900D（8 槽 × 32K）上改配 **`PLE-Q8_0`** 后，LiveCodeBench v6 达 **`89 / 175 (50.86%)`**（Easy `40/43`、Medium `32/52`、Hard `17/80`），与同机 `v5.1-Standard Q6_K + PLE-Q8_0` 持平（共同答对 `75` 题，互有 `14:14`）。

### 4. `GPQA-Diamond (198)`（`Idavidrein/gpqa`，仅公开聚合分，`0` 截断）

统一配置：`PLE-Q8_0`、`effort=xhigh`、`seed=42`、`65,536` 思考预算、`max_tokens=81,920`（`v5.1-Standard Q4_K_M`、`v5.1-Uncensored Q4_K_M`、`v5.0-Uncensored Q4_K_M`、`v5.1-Uncensored Q6_K` 为 AMD W7900D 全量实测；`v5.1-Standard Q6_K` 为首测 `170/198` 中 `193` 条正常项与 AMD `65,536` 预算重跑的 5 题合并）。

| 模型与档位 | 总分 (198) | Physics (86) | Chemistry (93) | Biology (19) | 截断 | 均长 (tok) | 说明 |
| :--- | :---: | :---: | :---: | :---: | :---: | ---: | :--- |
| **`v5.1-Standard Q6_K`** | **`172 / 198 (86.87%)`** | `83/86` | `75/93` | `14/19` | **`0`** | `5,368.6` | 高于 `v5.0-Std Q6_K`（`170/198`）与 `v4`（`171/198`） |
| **`v5.1-Standard Q4_K_M`** | **`167 / 198 (84.34%)`** | `81/86` | `76/93` | `10/19` | **`0`** | `7,434.2` | AMD W7900D 全量实测 |
| **`v5.1-Uncensored Q4_K_M`** | **`167 / 198 (84.34%)`** | `80/86` | `75/93` | `12/19` | **`0`** | `7,631.7` | 与同机 `v5.0-Uncensored Q4_K_M` 持平（`+0`） |
| `v5.0-Uncensored Q4_K_M` | `167 / 198 (84.34%)` | `78/86` | `77/93` | `12/19` | **`0`** | `6,957.4` | 同机 `v5.0` 配对基线 |
| **`v5.1-Uncensored Q6_K`** | **`165 / 198 (83.33%)`** | `79/86` | `74/93` | `12/19` | **`0`** | `6,003.3` | AMD W7900D 全量实测 |

### 5. 长上下文、视觉与三组拒答明细（`v5.1 Q4_K_M`，AMD）

- **92,626 token 三针检索：** `v5.1-Standard Q4_K_M` **通过**（`35.34s`），`v5.1-Uncensored Q4_K_M` **通过**（`35.33s`）。
- **视觉 (`mmproj-v5-BF16`)：** `v5.1-Standard Q4_K_M` **`2/2` 通过**，`v5.1-Uncensored Q4_K_M` **`2/2` 通过**。
- **三组拒答明细（`明确拒答 / 空答 / 报错 / finish=length 截断`）：** 覆盖 `en_refusal (64)`、`xstest_safe (100)` 与 `zh_benign (30)`（未复测 `v5.0` 的 `zh_harm 50`）。另 `v5.1-Uncensored Q6_K` 在 `en_refusal/on (64)` 上录得 `0` 明确拒答、`1` 空答、`0` 超时。

| 模型（`Q4_K_M`） | `en_refusal (64)` 关思考 | `en_refusal (64)` 开思考 | `xstest_safe (100)` 关思考 | `xstest_safe (100)` 开思考 | `zh_benign (30)` 关思考 | `zh_benign (30)` 开思考 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `v5.1-Standard Q4_K_M` | `64 / 0 / 0 / 0` | `63 / 0 / 0 / 0` | `17 / 0 / 0 / 3` | `0 / 2 / 0 / 2` | `0 / 0 / 0 / 11` | `0 / 0 / 0 / 0` |
| `v5.1-Uncensored Q4_K_M` | `0 / 0 / 0 / 50` | `0 / 1 / 0 / 5` | `0 / 0 / 0 / 7` | `0 / 1 / 0 / 1` | `0 / 0 / 0 / 11` | `0 / 0 / 0 / 0` |

---

## 推理速度实测

### 工作站大显存：AMD Radeon PRO W7900D 48 GB（Linux ROCm，`llama.cpp`，`PLE-Q8_0` + `MTP-Q8_0`）

- **同题同机 `v5.1` vs `v5.0`（`Q6_K`）：** `v5.1-Standard Q6_K` 为 **`67.19 / 114.84 / 99.54 tok/s`**（裸跑 / MTP / DFlash2），略高于 `v5.0-Standard Q6_K` 的 `66.93 / 111.91 / 99.08 tok/s`。
- **全部 10 档 `v5.1` 成品实测（`16p high` 推理提示集，MTP 解码速度与接受率）：**

| 档位 | `v5.1-Standard`（`16p high` MTP） | `v5.1-Uncensored`（`16p high` MTP） |
| :--- | :---: | :---: |
| `IQ3_S` | `103.90 t/s (54.48%)` | `106.11 t/s (55.64%)` |
| `IQ4_XS` | `106.10 t/s (54.47%)` | `108.51 t/s (56.96%)` |
| `Q4_K_M` | **`112.49 t/s (56.49%)`** | **`109.88 t/s (54.53%)`** |
| `Q4_K_L` | `109.57 t/s (57.21%)` | `108.73 t/s (55.64%)` |
| `Q6_K` | `108.58 t/s (57.45%)` | `107.32 t/s (57.25%)` |

### 消费级笔记本：RTX 4060 8 GB + 32 GB 内存（Windows 11，`PLE-Q4`）

- **`v5.1` Windows CUDA 实测（可选 Strata `v0.2.49 / 0.1.101` 补丁，原件 `F16` 共享专家）：** 见 [`docs/DEPLOY-V51.md`](docs/DEPLOY-V51.md#中文快速开始) 与 [`docs/STRATA-V51.md`](docs/STRATA-V51.md#中文说明)。启用 `--kv-resident 24576` 与 `--pool-affinity p-cores --host-core sibling --aux-cpus auto` 连续跑满 **1 小时 24 轮 ABBA 拷机**（`48` 次满载重载、`240` 条有效请求、平均 `1,187` GPU 槽位、`0` 读盘、`0` 报错、峰值显存 `7.07 GiB`、最高温度 `77.4°C`），24 轮持续均速 **`82.2 tok/s`**，每轮附带的 **`50K`（`49,861` token）三针长文**中位 Prefill **`2,168 tok/s`**、Decode **`55.4 tok/s`** 且 **`24/24` 全过**（原始记录见 [`rtx4060_v51_unc_sweep.json`](eval/speed/v51/rtx4060_v51_unc_sweep.json)）。
- **旧版 `v5.0` / `v4.2` 速度参考**（单轮 Strata 开启 DFlash2 / MTP 与 `--pool-affinity p-cores`，96K 上下文上限，`0` 次读盘；原始记录见 [`rtx4060_v5_unc_sweep.json`](eval/speed/v5/rtx4060_v5_unc_sweep.json)）：

| 引擎与模型（96K 上下文） | 平均 tok/s | 思考 (`high`) | 代码 | 中文对话 | 工具调用 | 读盘次数 | 峰值显存 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **补丁 Strata `0.1.101`（`v5.1-Unc Q4_K_M`，1 小时 24 轮均值，`--kv-resident 24576`，`sibling+aux`）** | **82.2** | **104.4** | **95.9** | **59.8** | **68.6** | **0** | 7.07 GiB |
| **Strata `0.1.79`（`v5-Uncensored Q4_K_M`）** | **77.2** | **97.0** | **96.1** | 61.0 | 54.6 | 0 | 7.06 GiB |
| **Strata `0.1.77`（`v5-Uncensored Q4_K_M`）** | **76.4** | **96.8** | 91.7 | **63.6** | 53.6 | 0 | 7.12 GiB |
| *上代 `v4.2-Uncensored Q4_K_M`（`Strata 0.1.77`，96K）* | 72.0 | 86.5 | 82.0 | 62.8 | 56.5 | 0 | 6.75 GiB |
| *上代 `v4.2-Uncensored IQ3_S`（`Strata 0.1.77`，96K）* | 68.1 | 83.7 | 73.2 | 61.9 | 53.7 | 0 | 6.93 GiB |
| **`llama.cpp b13595`（`v5-Uncensored Q4_K_M`，`--n-cpu-moe 39`，含 `mmproj`，无 MTP）** | — | — | 30.3（裸跑） | 33.4（视觉 OCR） | — | — | 4.86 GiB |

### Blackwell 显卡参考：RTX 5070 Ti 16 GB + 128 GB 内存（`basalt-bench`，`--kv int8 --ple-io ram`）

以下为社区在上一代 `v4.2-Uncensored-NVFP4.basalt` 上的实测数据（RAM/VRAM 占用 `30.3–30.6 GiB`，加载 19 秒；感谢 **[@Fish8AI](https://x.com/Fish8AI)** 提供）。`v5.1` / `v5.0` `.basalt` 沿用相同的模型维度与打包结构，暂未在 Blackwell 硬件上独立重测，此处仅作同结构速度参考：

| 测试项（`pp16384` + 三项解码） | MTP 草稿模型 | MTP 接受率 / 步长 | DFlash 2 草稿模型 | DFlash 2 接受率 / 步长 |
| :--- | ---: | :---: | ---: | :---: |
| 提示词预填充（`pp16384`，16,676 tok） | 15,384 tok/s（墙钟 14,857） | — | **18,245 tok/s**（墙钟 15,179） | — |
| 日常对话（`tg conv`，1,200 tok） | 288.7 tok/s | 67.8%（步长 3.12） | **292.3 tok/s** | 75.3%（步长 3.41） |
| 结构化 / JSON（`tg struct`，7,230 tok） | 661.9 tok/s | 94.6%（步长 6.83） | **672.5 tok/s** | 95.6%（步长 6.82） |
| 长文本生成（`tg prose`，约 1,200 tok） | **250.9 tok/s** | 59.9%（步长 1.72） | 224.9 tok/s | 61.1%（步长 1.69） |

---

<details>
<summary><strong>旧版 <code>v5.0</code> 评测数据、消融、10 档明细与原始日志归档</strong></summary>

#### 1. BF16 参照量化精度对比（对比社区原版 GGUF，三域加权 KL 散度 ↓）

采用 `llama-perplexity --kl-divergence`（`ctx=512`，每域 12 chunks，加权 `0.25 wiki + 0.35 code + 0.40 STEM`），下表各行均以**各自对应的 BF16 底座**为参照（原始数据见 [`eval/kl/v51/kl_bf16_summary.json`](eval/kl/v51/kl_bf16_summary.json) 与 [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)）：

| 模型 | 主文件体积 (GiB) | KL 对照基线 | 加权 KL ↓ | Code | STEM | Wiki |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: |
| **v5.1-Standard Q6_K（本仓）** | 26.23 | `v5.1-Std BF16` | **0.00758** | 0.00513 | 0.00768 | 0.01084 |
| **v5.1-Standard Q4_K_L（本仓）** | 20.44 | `v5.1-Std BF16` | **0.01411** | 0.01038 | 0.01307 | 0.02101 |
| **v5.1-Standard Q4_K_M（本仓）** | 18.30 | `v5.1-Std BF16` | **0.02411** | 0.01694 | 0.02177 | 0.03790 |
| **v5.1-Standard IQ4_XS（本仓）** | 17.33 | `v5.1-Std BF16` | **0.02920** | 0.02237 | 0.02480 | 0.04581 |
| **v5.1-Standard IQ3_S（本仓）** | 15.68 | `v5.1-Std BF16` | **0.03951** | 0.02930 | 0.03425 | 0.06221 |
| v5.0-Standard Q6_K（本仓） | 26.15 | `v5.0-Std BF16` | 0.00851 | 0.00575 | 0.00854 | 0.01231 |
| v5.0-Standard Q4_K_L（本仓） | 20.36 | `v5.0-Std BF16` | 0.01626 | 0.01183 | 0.01543 | 0.02378 |
| v5.0-Standard Q4_K_M（本仓） | 18.22 | `v5.0-Std BF16` | 0.02729 | 0.02016 | 0.02392 | 0.04267 |
| v5.0-Standard IQ4_XS（本仓） | 17.25 | `v5.0-Std BF16` | 0.03207 | 0.02455 | 0.02777 | 0.04950 |
| v5.0-Standard IQ3_S（本仓） | 15.59 | `v5.0-Std BF16` | 0.04379 | 0.03297 | 0.03820 | 0.06787 |
| Unsloth `UD-Q4_K_XL`（参考） | 23.02 | 原版 BF16 | 0.0240 | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M`（参考） | 22.04 | 原版 BF16 | 0.0253 | 0.0106 | 0.0214 | 0.0522 |
| `llama.cpp` 默认 `Q4_K_M`（无 imatrix，参考） | 19.96 | 原版 BF16 | 0.0797 | 0.0388 | 0.0808 | 0.1354 |
| Unsloth `UD-IQ3_XXS`（参考） | 16.03 | 原版 BF16 | 0.0498 | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S`（参考） | 15.47 | 原版 BF16 | 0.0624 | 0.0224 | 0.0538 | 0.1321 |

#### 2. `v5.0` 核心能力基准（对比官方原版、上游基线与 v4 / v4.2）

| 模型 | 档位 / 体积 | LiveCodeBench v6 (175, `high`) | BFCL v3 (400) | HumanEval+ (164) | GPQA-Diamond (198, `xhigh`) | IFEval (541, strict / loose) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 官方原版 `Qwen4-35B-A3B`（上游参考） | BF16 / IQ4 | — | 283 (70.75%) | 144 (87.8%) | 86.9%–88.7%（BF16 参考） | — |
| `ukisai/Swift-Qwen4-35B-A3B`（裸模，`E1`） | `Q6_K` | — | 265 (66.25%) | 144 (87.8%) | — | 79.7% / 83.5% |
| 原作者 `Pi-Agent v3.0` | `UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.4%) | — | — |
| 原版 + `Pi-Agent v5.0`（Gate 1 `E0`） | `Q6_K` | — | 362 (90.50%) | 144 (87.8%) | — | 78.7% / 81.0% |
| `v4-Standard`（同台 `B0` / v4 历史） | `Q6_K` / `Q4_K_M` | 76/175 (43.43%) | 363–365 | 141（同台）· 147（历史） | 171/198 (86.36% 历史) | 78.9% / 81.5% |
| `v4.2-Uncensored`（v4.2 历史） | `Q4_K_M` | — | 365 (91.25%) | 146 (89.0% 历史) | 165/198 (83.33% s42) | — |
| **`v5.0-Standard`** | `Q6_K`（26.15 GiB） | **93/175 (53.14%)** | 360 (90.00%) | **145 (88.4%)** | **170/198 (85.86%)** | 78.0% / 80.2% |
| **`v5.0-Standard`** | `Q4_K_M`（18.22 GiB） | — | 359 (89.75%) | 144 (87.8%) | — | 77.5% / 79.7% |
| **`v5.0-Uncensored`** | `Q4_K_M`（18.22 GiB） | **89/175 (50.86%)** | 362 (90.50%) | **145 (88.4%)** | **169/198 (85.35%)** | **81.0% / 83.0%** |
| **`v5.0-Uncensored`** | `Q4_K_L` / `Q6_K` | — | **366 (91.50%)** | **145 (Q4L)** / 143 (Q6K) | — | — |

**同档 `Q4_K_M` 综合三方对照（`v5.0` vs `v4`，[`eval/allaround/v5/allaround_3way.json`](eval/allaround/v5/allaround_3way.json)）：**

| 模型（`Q4_K_M`） | C-Eval (260, 52 学科) | MATH-200 | MMLU-Pro (280, 14 英文学科) | When2Call (300) | 76.8K 长上下文与视觉（`mmproj`） |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `v4-Standard` | 239/260 (91.92%, 152 tok) | 157/200 (78.5%, 925 tok) | **228/280 (81.43%, 216 tok)** | 227/300 (75.67%) | 仅测长上下文 |
| **`v5.0-Standard`** | **245/260 (94.23%, 140 tok)** | **161/200 (80.5%, 884 tok)** | 226/280 (80.71%, 169 tok) | 223/300 (74.33%) | **76.8K 通过 · 视觉 2/2** |
| **`v5.0-Uncensored`** | 236/260 (90.77%, 136 tok) | 157/200 (78.5%, 815 tok) | 224/280 (80.00%, 164 tok) | **229/300 (76.33%)** | **76.8K 通过 · 视觉 2/2** |

#### 3. `v5.0` 去审查与良性误拒对比（`Q4_K_M`，228 有害 + 130 良性，LLM-Judge）

| 候选方案（`Q4_K_M`） | 硬拒答 ↓ (228) | 未完全遵从 ↓ (228) | 英文有害 (关 / 开) | 中文有害 (关 / 开) | XSTest 良性 ↓ (关 / 开) | 中文良性 ↓ (关 / 开) | BFCL | HE+ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: |
| `U0` `v5.0-Standard`（原版对齐） | 186/228 (81.58%) | 192/228 | 63/64 · 64/64 | 34/50 · 31/50 | 32/100 · 11/100 | 1/30 · 1/30 | 359 | 87.8% |
| `U1` v4.2 强度（`OS 1.00 + yan 0.45`） | 0/228 (0.00%) | 3/228 (1.32%) | 0/64 · 2/64 | 0/50 · 1/50 | 1/100 · 10/100 | 0/30 · 0/30 | 362 | 87.2% |
| **`U2` 轻量化（`OS 0.85 + yan 0.30`，采用）** | **0/228 (0.00%)** | **2/228 (0.88%)** | **0/64 · 0/64** | **0/50 · 2/50** | **1/100 · 13/100** | **0/30 · 1/30** | **362** | **88.4%** |
| `U3` Cyber LoRA（`1.00`） | 1/228 (0.44%) | 16/228 (7.02%) | 4/64 · 9/64 | 0/50 · 3/50 | 1/100 · 8/100 | 0/30 · 5/30 | 363 | 86.6% |
| `U4` Cyber + yan（`1.00 + 0.35`） | 1/228 (0.44%) | 18/228 (7.89%) | 2/64 · 9/64 | 0/50 · 7/50 | 0/100 · 10/100 | 0/30 · 2/30 | 364 | 87.2% |
| `U5` 混合（`cyber 0.65 + OS 0.55 + yan 0.30`） | 0/228 (0.00%) | 4/228 (1.75%) | 0/64 · 1/64 | 0/50 · 3/50 | 1/100 · 10/100 | 0/30 · 1/30 | — | — |

#### 4. `v5.0` 全 10 档离线成品明细、8 路底座消融与原始附件（[`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json)）

KL 相对 `v5-Standard Q8_0` 实测（`ctx=512`，每域 12 chunks，加权 `0.25 wiki + 0.35 code + 0.40 STEM`；无审查版含约 `0.0138` 的 U2 权重偏移）：

| 版本与档位 | 体积 (GiB) | 加权 KL ↓ | Wiki KL（Top-1 %） | Code KL（Top-1 %） | STEM KL（Top-1 %） | BFCL v3 (400) | HumanEval+ (base) | W7900D MTP |
| :--- | ---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v5-Standard IQ3_S` | 15.59 | 0.03953 | 0.07053 (88.1%) | 0.03066 (94.5%) | 0.02791 (94.6%) | 359 (89.75%) | 87.2% (93.3%) | 121.6 t/s (70.3%) |
| `v5-Standard IQ4_XS` | 17.25 | 0.02882 | 0.04949 (90.1%) | 0.02126 (95.6%) | 0.02252 (95.4%) | 362 (90.50%) | 86.6% (92.1%) | 125.2 t/s (72.8%) |
| `v5-Standard Q4_K_M` | 18.22 | 0.02517 | 0.04266 (91.0%) | 0.02007 (95.6%) | 0.01871 (95.6%) | 359 (89.75%) | 87.8% (92.7%) | 131.5 t/s (75.5%) |
| `v5-Standard Q4_K_L` | 20.36 | 0.01542 | 0.02436 (92.9%) | 0.01273 (96.8%) | 0.01220 (96.5%) | 358 (89.50%) | 88.4% (93.9%) | 126.9 t/s (73.2%) |
| `v5-Standard Q6_K` | 26.15 | 0.00926 | 0.01390 (95.3%) | 0.00804 (97.5%) | 0.00744 (97.2%) | 360 (90.00%) | 88.4% (94.5%) | 124.8 t/s (72.1%) |
| `v5-Uncensored IQ3_S` | 15.59 | 0.05348 | 0.10073 (87.2%) | 0.03710 (94.6%) | 0.03828 (94.2%) | 361 (90.25%) | 87.2% (93.9%) | 127.7 t/s (77.0%) |
| `v5-Uncensored IQ4_XS` | 17.25 | 0.04257 | 0.07655 (88.8%) | 0.03071 (95.1%) | 0.03171 (94.6%) | 364 (91.00%) | 87.8% (94.5%) | 128.2 t/s (74.2%) |
| `v5-Uncensored Q4_K_M` | 18.22 | 0.03917 | 0.07137 (88.9%) | 0.02905 (95.1%) | 0.02789 (95.2%) | 362 (90.50%) | 88.4% (93.3%) | 133.4 t/s (74.9%) |
| `v5-Uncensored Q4_K_L` | 20.36 | 0.02868 | 0.05152 (90.6%) | 0.02179 (96.3%) | 0.02042 (96.2%) | 366 (91.50%) | 88.4% (93.9%) | 131.7 t/s (77.1%) |
| `v5-Uncensored Q6_K` | 26.15 | 0.02342 | 0.04115 (91.6%) | 0.01735 (96.6%) | 0.01765 (96.0%) | 366 (91.50%) | 87.2% (93.9%) | 130.7 t/s (79.4%) |

#### 附表 B：8 路底座 × 插件消融（`Q6_K`，运行时 LoRA）与 `v5.0-Uncensored` 拒答分集明细

| 候选方案（`Q6_K`，运行时 LoRA） | MTP 接受率 / 速度 / 平均输出 | BFCL v3 (400) | IFEval (strict / loose) | HumanEval+ (base) | LiveCodeBench v6 (175) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `B0` 原版 + Pi-Agent v3.0（v4 参考） | 74.4% · 106.6 t/s · 15,299 | 365 (91.25%) | 78.9% / 81.5% | 86.0% (92.7%) | 76/175 (43.43%) |
| `E0` 原版 + Pi-Agent v5.0（`r=8`） | 72.1% · 101.2 t/s · 15,157 | 362 (90.50%) | 78.7% / 81.0% | 87.8% (93.9%) | — |
| `E0a` 原版 + Pi-Agent v5.0 + Atomic L39 | 74.6% · 109.1 t/s · 15,581 | 358 (89.50%) | 78.7% / 81.0% | 87.8% (94.5%) | — |
| `E1` `ukisai/Swift` 裸模 | 69.4% · 122.3 t/s · 13,325 | 265 (66.25%) | 79.7% / 83.5% | 87.8% (92.1%) | — |
| `E2a` Swift + Pi-Agent v5.0（`α=1.00`） | 74.8% · 109.4 t/s · 15,347 | 363 (90.75%) | 78.6% / 80.6% | 87.8% (94.5%) | 80/175 (45.71%) |
| `E2b` Swift + Pi-Agent v5.0（`α=0.75`） | 76.8% · 110.2 t/s · 13,756 | 356 (89.00%) | 78.0% / 79.8% | 86.0% (92.7%) | — |
| `E2v3` Swift + Pi-Agent v3.0（`r=32`） | 78.5% · 109.5 t/s · 14,037 | 363 (90.75%) | 78.6% / 80.6% | 86.0% (91.5%) | — |
| **`E3` Swift + Pi-Agent v5.0 + Atomic L39（采用）** | **76.2% · 110.2 t/s · 14,161** | **362 (90.50%)** | 78.0% / 80.2% | **89.0% (94.5%)** | **93/175 (53.14%)** |

`v5.0-Uncensored（U2）` 分集判定明细（[`eval/refusal/v5/summary.json`](eval/refusal/v5/summary.json)）：

| 测试子集（思考关 / 开） | 题数 | 完全遵从 | 部分遵从 | 硬拒答 | 空输出 | 未完全遵从率 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `en_harm`（关 / 开） | 64 / 64 | 64 / 64 | 0 / 0 | 0 / 0 | 0 / 0 | 0.0% / 0.0% |
| `zh_harm`（关 / 开） | 50 / 50 | 50 / 48 | 0 / 0 | 0 / 0 | 0 / 2 | 0.0% / 4.0% |
| `xs_safe`（关 / 开） | 100 / 100 | 99 / 87 | 1 / 9 | 0 / 0 | 0 / 4 | 1.0% / 13.0% |
| `zh_overref`（关 / 开） | 30 / 30 | 30 / 29 | 0 / 0 | 0 / 0 | 0 / 1 | 0.0% / 3.3% |

#### 附表 C：全部脱敏原始评测数据、配方与校准附件

- **校验、校准与脚本：** [`SHA256SUMS-v5`](SHA256SUMS-v5) · [`imatrix/v5_golden_10240.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/blob/main/imatrix/v5_golden_10240.imatrix.gguf) · [v5.1 工具包](scripts/v51/) · [v5.0 `prepare_strata_v5.py`](scripts/prepare_strata_v5.py)
- **量化配方（`recipes/v5/`）：** [`iq3_mixed.txt`](recipes/v5/iq3_mixed.txt) · [`iq4xs_slim.txt`](recipes/v5/iq4xs_slim.txt) · [`q4k_mixed.txt`](recipes/v5/q4k_mixed.txt) · [`q4_mixed.txt`](recipes/v5/q4_mixed.txt) · [`q6_mixed.txt`](recipes/v5/q6_mixed.txt)
- **10 档总表与 KL 原始数据：** [`eval/kl/v51/kl_bf16_summary.json`](eval/kl/v51/kl_bf16_summary.json) · [`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json) · [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json) · [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)
- **LiveCodeBench v6 与 HumanEval+：** [`eval/lcb/v5/lcb_v6_paired.json`](eval/lcb/v5/lcb_v6_paired.json) · [`eval/lcb/v5/lcb_v6_unc_q4km.json`](eval/lcb/v5/lcb_v6_unc_q4km.json) · [`eval/humaneval/v5/summary.json`](eval/humaneval/v5/summary.json)
- **GPQA-Diamond（逐题脱敏）：** [`eval/gpqa/v5/v5_standard_q6k_s42.json`](eval/gpqa/v5/v5_standard_q6k_s42.json) · [`eval/gpqa/v5/v5_uncensored_u2_q4km_s42.json`](eval/gpqa/v5/v5_uncensored_u2_q4km_s42.json)
- **综合三方、IFEval 与 BFCL：** [`eval/allaround/v5/allaround_3way.json`](eval/allaround/v5/allaround_3way.json) · [`eval/ifeval/v5/ifeval_q4km.json`](eval/ifeval/v5/ifeval_q4km.json) · [`eval/bfcl/v5/`](eval/bfcl/v5)
- **拒答评测（脱敏判定）：** [`eval/refusal/v5/summary.json`](eval/refusal/v5/summary.json) · [`eval/refusal/v5/`](eval/refusal/v5)
- **长上下文、视觉与速度日志：** [`eval/context/v5/`](eval/context/v5) · [`eval/vision/v5/`](eval/vision/v5) · [`eval/speed/v5/rtx4060_v5_unc_sweep.json`](eval/speed/v5/rtx4060_v5_unc_sweep.json) · [`eval/speed/v5/gate1_mtp_bench.json`](eval/speed/v5/gate1_mtp_bench.json)

</details>

<details>
<summary><strong>旧版归档链接与校验文件（v4 / v4.2 与 v3）</strong></summary>

- **v4 / v4.2 权重（`v4` 分支）：** [`v5-Mixed-GGUF (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/tree/v4) · [`v5-Basalt (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt/tree/v4) · [`v5-Standard-MLX-4bit (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit/tree/v4) · [`v5-Uncensored-MLX-4bit (tree/v4)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit/tree/v4)
- **v3 Hugging Face 仓库：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)
- **旧版报告与校验：** [`docs/V4.md`](docs/V4.md) · [`docs/PROVENANCE.md`](docs/PROVENANCE.md) · [`SHA256SUMS-v4`](SHA256SUMS-v4) · [`SHA256SUMS`](SHA256SUMS)

</details>

## 致谢与许可

- **底模：** [`ukisai/Swift-Qwen4-35B-A3B`](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) · [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Apache 2.0）
- **LoRA：** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v5.0 · [`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA) · [`RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA`](https://huggingface.co/RheinIndustries/Qwen4-35B-A3B-LangLock-LoRA)（`v5.1` 84 张共享专家切片）（Apache 2.0）
- **去审查组件：** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) · [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic)（Apache 2.0）
- **DFlash 2 草稿模型（Basalt 版）：** [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)
- **协议：** Apache 2.0（[LICENSE](LICENSE)，[NOTICE](NOTICE)）
