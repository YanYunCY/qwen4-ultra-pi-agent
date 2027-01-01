<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# Qwen4-35B-A3B Pi-Agent v5.1 / v5.0

> **v5.1 GGUF 在 Windows CUDA 上的兼容性**　可用 llama.cpp 加载主文件和外置 PLE。Strata 引擎 0.1.79 和 0.1.100 在无审查 Q4_K_M 上未能完成 DFlash2 预热。[本项目的 Strata v0.2.48 可选源码补丁](docs/STRATA-V51.md) 支持直接读取 84 张 F16 共享专家矩阵。重压为 Q8_0 会改变目标权重。旧版速度仅供参考。

> **新增 — `v5.1` 全线 14 档（`Standard` + `Uncensored` 代码与 Agent 增强版：10 档 GGUF + 2 套 MLX 4-bit + 2 包 Basalt NVFP4）**：在 `v5.0` 上仅以 `F16` 精度更新 84 张共享专家矩阵（IQ3_S 主文件增加 `99.09 MiB`，其他 GGUF 档各增加 `78.75 MiB`，其余 797 张张量与对应 `v5.0` 档位逐字节一致，`IQ3_S` 由同底 `Q6_K` `Q8_0` 源重建；100% 原样复用外置 `PLE-Q4` / `PLE-Q8_0`、`MTP`、`DFlash2` 与 `mmproj-Qwen4-35B-A3B-v5-BF16.gguf`）。AMD 同机同口径 `Q6_K` 对照 `v5.0-Standard`：**LCB v6（175 题，本地沙盒实测）`81 → 89 (+8)`**、**HumanEval+ `143 → 148 (+5)`**、**BFCL v3 `358 → 363 (+5)`**、**When2Call `268 → 271 (+3)`**、**Decision128 `127 → 128` 满分**、**MMLU-Pro `224 → 228 (+4)`**、**三轮多语循环 `4 → 0`**、**MTP `114.84 tok/s`**；主力 **`v5.1-Standard Q4_K_M`**（主 `18.30 GiB` / 含 `PLE-Q4` `29.02 GiB`）实测 **HumanEval+ `147/164`（base `155`）**、**BFCL `361/400`**、**When2Call `269/300`**、**Pi 真实多轮仓库编程 `4/4`**（对照 `v5.0 Q4_K_M` `3/4`）、**`AGENTS.md` `zhrag 24/24 (8/8 满分, 0 漏词)`**、92.6K 长上下文与视觉 `2/2` 全通过。**`v5.1-Uncensored`** 实测 **BFCL `365–368/400`**、**LCB v6 `91/175`（`Q6_K`，本地沙盒实测，跨后端）**、**IFEval `431–435/541`**、`en_refusal (64)` `0` 条明确拒答、92.6K 长上下文与视觉 `2/2` 全通过。
> - **明确取舍说明（标准版 `IFEval`）**：`v5.1-Standard` 严格版 `IFEval (541)` 为 `422/541 (78.00%)`，相对 `v5.0-Standard` `436/541 (80.59%)` 下降 `-14` 题（主要集中在最低字数/句数下限与关键词计数约束；`v5.1-Uncensored` 为 `Q4_K_M 431` / `Q6_K 435`）。**原有 `v5.0` 全线 14 档均完整保留**（GGUF 与 Basalt 同仓共存，两套 MLX 仓的 `v5.0` 完整保留在 `tree/v5.0` 分支，全部 4 个 HF 仓的 `v4` 分支不动），偏重严格长度与格式约束的场景建议继续选用 `v5.0-Standard`。
> - **`GPQA-Diamond 198`（`Idavidrein/gpqa`，遵循防污染规范仅公开聚合汇总分，不公开原题文本与逐题完整输出）**：
>   - **同机同 `65,536` 思考预算 `Q4_K_M`（`seed=42`，`xhigh`，`PLE-Q8_0`）**：`v5.1-Standard Q4_K_M` **`167 / 198（84.34%，0 截断）`**、`v5.1-Uncensored Q4_K_M` **`167 / 198（84.34%，0 截断）`**，与同配 `v5.0-Uncensored Q4_K_M` **`167 / 198（84.34%，0 截断）`** 完全持平（`+0`）。
>   - **`v5.1-Standard Q6_K`（`seed=42`，`xhigh`，`max_tokens=81,920`，未显式设 `65,536` 思考预算）**：**`170 / 198（85.86%）`**（Biology `13/19`、Chemistry `74/93`、Physics `83/86`；截断 `4` 题、未解析 `3` 题；历史对照 `v5.0-Standard Q6_K` 设 `65,536` 预算为 `170 / 198`、0 截断，两者预算未对齐）。完整技术报告：**[`docs/V51.md`](docs/V51.md)** · 校验清单：**[`SHA256SUMS-v5.1`](SHA256SUMS-v5.1)**。

基于 **`ukisai/Swift-Qwen4-35B-A3B`** 与 **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`（v5.0，rev `7b44f1f1`）**、**`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`（L39 `q/v_proj`）** 在 FP32 精度下融合后导出的多平台混合精度模型。覆盖三类运行环境：标准 **GGUF**（`llama.cpp` / Strata，v5.1 适配见上方说明，配套共用 BF16 视觉 `mmproj`）、**Apple Silicon MLX 4-bit**（OXIL / `mlx-lm`）以及 **NVIDIA Blackwell Basalt NVFP4**（`jesdga95/basalt`）。

## 先下载这两个文件

**代码与 Agent 首选：`v5.1-Standard Q4_K_M`** —— 下载 [Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf?download=true)（19.64 GB）和 [Qwen4-35B-A3B-PLE-Q4.gguf](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（11.52 GB）；需要无审查请选 **`v5.1-Uncensored Q4_K_M`**（[Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf?download=true)，19.64 GB）；若偏重严格 `IFEval` 字数/格式约束请选 **`v5.0-Standard Q4_K_M`**（[Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true)，19.56 GB）；如需看图再补下 [mmproj-Qwen4-35B-A3B-v5-BF16.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true)（903 MB）。这些是磁盘体积，并不是显存门槛。HF 自动生成的 `:Q4_K_M` 命令不区分 v5.1/v5.0 或 Standard/Uncensored，也不会拉取仓库外的 PLE，请按完整文件名选择。

- **Windows / RTX 4060 笔记本 8 GB + 32 GB 内存**　[v5.1 配置与限制](docs/STRATA-V51.md) · [旧版部署与测速](docs/WINDOWS.md)
- **Linux / 大显存：** 看 [llama.cpp / ROCm 指南](docs/RUNTIME.md)。先不加草稿模型，确认纯文本能正常生成后再启用 MTP；需要多模态时追加 `--mmproj`。

## 平台与格式索引

| 运行环境 / 平台 | `v5.1-Standard`（新增） | `v5.1-Uncensored`（新增） | `v5.0`（保留） | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| **GGUF**（`llama.cpp`、Strata、Ollama、LM Studio） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（5 档：`IQ3_S`–`Q6_K`） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（5 档：`IQ3_S`–`Q6_K`） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（10 档：Std + Unc） | 标准 `--no-ple --no-nextn` 文件 + 共用 `mmproj-BF16`（861 MiB）；搭配上游共用 `PLE-Q4` 或 `PLE-Q8_0` |
| **Apple Silicon MLX 4-bit**（OXIL、`mlx-lm`） | [`v5-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit)（`main`） | [`v5-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit)（`main`） | [`Std (tree/v5.0)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit/tree/v5.0) · [`Unc (tree/v5.0)`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit/tree/v5.0) | 32.80 GiB 混合精度 MLX（`mlx 0.33.0`：稠密层 8-bit、`lm_head` 6-bit、专家与 `gs=32` PLE 4-bit；含 MTP 与视觉塔；缺实机运行态实测 `—`） |
| **NVIDIA Blackwell Basalt**（`jesdga95/basalt`） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`v5.1-Standard-NVFP4.basalt`，31.90 GiB） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`v5.1-Uncensored-NVFP4.basalt`，31.90 GiB） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`v5-Standard` + `v5-Uncensored`） | 单文件 `.basalt`：GPU 列加权 NVFP4 专家、INT8 稠密与输出头、FP8 超连接、IQ4_NL PLE、DFlash 2、MTP、视觉塔（缺实机运行态实测 `—`） |

- **Hugging Face 全平台合集：** [`Qwen4-35B-A3B Pi-Agent v5.0`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v50-swift-edition-6b20a95d15b6d7a0e23e18b7) · **技术报告与原始日志：** [docs/V5.md](docs/V5.md) · **部署文档：** [Windows / RTX 4060 Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [脚本目录](scripts/)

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

---

## GGUF 模型下载

任选下方 **1 份主体 GGUF** 并搭配 **1 份上游共用 PLE 文件**（消费级显卡选 `PLE-Q4.gguf`，48 GB 及以上显存选 `PLE-Q8_0.gguf`），需要视觉能力时再搭配 `mmproj`。完整校验码见 [`SHA256SUMS-v5.1`](SHA256SUMS-v5.1) · [`SHA256SUMS-v5`](SHA256SUMS-v5)。

| 版本与档位 | 主文件 / +PLE (GiB) | 加权 KL ↓ | 适用硬件 |
| :--- | :---: | ---: | :--- |
| **[`v5.1-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-IQ3_S.gguf?download=true)** *(新增)* | `15.68 / 26.41` | `0.03951` *(对 `v5.1-Std BF16`)* | 8–16 GB 显存 / 内存余量紧张（`llama.cpp`） |
| **[`v5.1-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-IQ4_XS.gguf?download=true)** *(新增)* | `17.33 / 28.06` | `0.02920` *(对 `v5.1-Std BF16`)* | 8–16 GB 显存，轻量 4-bit（`llama.cpp`） |
| **[`v5.1-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_M.gguf?download=true)** *(代码/Agent 推荐)* | **`18.30 / 29.02`** | **`0.02411`** *(对 `v5.1-Std BF16`)* | 8–12 GB 显存 + 32 GB 内存（代码/Agent 首选 `Q4_K_M`，`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| **[`v5.1-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q4_K_L.gguf?download=true)** *(新增)* | `20.44 / 31.17` | **`0.01411`** *(对 `v5.1-Std BF16`)* | 24 GB 显存（仅主体参考，另计运行开销） |
| **[`v5.1-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Standard-Mixed-Q6_K.gguf?download=true)** *(代码/Agent 高精)* | **`26.23 / 46.50`** *(+PLE-Q8)* | **`0.00758`** *(对 `v5.1-Std BF16`)* | 32–48 GB 显存（代码/Agent 推荐 `Q6_K`，`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| **[`v5.1-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-IQ3_S.gguf?download=true)** *(新增)* | `15.68 / 26.41` | `0.05256` *(对 `v5.1-Std BF16`，含 U2)* | 8–16 GB 显存 / 内存余量紧张（无审查版，`llama.cpp`） |
| **[`v5.1-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-IQ4_XS.gguf?download=true)** *(新增)* | `17.33 / 28.06` | `0.04184` *(对 `v5.1-Std BF16`，含 U2)* | 8–16 GB 显存，轻量 4-bit（无审查版，`llama.cpp`） |
| **[`v5.1-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_M.gguf?download=true)** *(无审查推荐)* | **`18.30 / 29.02`** | **`0.03622`** *(对 `v5.1-Std BF16`，含 U2)* | 8–12 GB 显存 + 32 GB 内存（无审查首选 `Q4_K_M`，`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| **[`v5.1-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q4_K_L.gguf?download=true)** *(新增)* | `20.44 / 31.17` | `0.02679` *(对 `v5.1-Std BF16`，含 U2)* | 24 GB 显存（无审查版，仅主体参考） |
| **[`v5.1-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5.1-Uncensored-Mixed-Q6_K.gguf?download=true)** *(无审查高精)* | **`26.23 / 46.50`** *(+PLE-Q8)* | **`0.01905`** *(对 `v5.1-Std BF16`，含 U2)* | 32–48 GB 显存（无审查推荐 `Q6_K`，`llama.cpp` / [Strata](docs/STRATA-V51.md)） |
| [`v5-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ3_S.gguf?download=true) | 15.59 | `0.03953` | 8–16 GB 显存 / 内存余量紧张（`llama.cpp`） |
| [`v5-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) | 17.25 | `0.02882` | 8–16 GB 显存，轻量 4-bit（`llama.cpp`） |
| [`v5-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.02517` | 8–12 GB 显存 + 32 GB 内存（标准版推荐 `Q4_K_M`，`llama.cpp` + Strata） |
| [`v5-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_L.gguf?download=true) | 20.36 | `0.01542` | 24 GB 显存（仅主体参考，另计运行开销） |
| [`v5-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.00926` | 32–48 GB 显存（本次测试中最接近 `Q8_0` 参考，`llama.cpp` + Strata） |
| [`v5-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.59 | `0.05348` | 8–16 GB 显存 / 内存余量紧张（无审查版，`llama.cpp`） |
| [`v5-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true) | 17.25 | `0.04257` | 8–16 GB 显存，轻量 4-bit（无审查版，`llama.cpp`） |
| [`v5-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.03917` | 8–12 GB 显存 + 32 GB 内存（无审查版推荐 `Q4_K_M`，`llama.cpp` + Strata） |
| [`v5-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_L.gguf?download=true) | 20.36 | `0.02868` | 24 GB 显存（无审查版） |
| [`v5-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.02342` | 32–48 GB 显存（无审查版，`llama.cpp` + Strata） |
| [`mmproj-Qwen4-35B-A3B-v5-BF16.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) | 0.84 | — | 可选共用 BF16 视觉编码器（861 MiB，标准版与无审查版通用） |

- **共用上游 PLE 文件（二选一）：** [`Qwen4-35B-A3B-PLE-Q4.gguf`（11.52 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（消费级设备）· [`Qwen4-35B-A3B-PLE-Q8_0.gguf`（21.76 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)（48 GB 及以上显存）

---

## 评测数据对照

### 1. 量化精度对比（三域加权 KL 散度 ↓）

采用 `llama-perplexity --kl-divergence`（ctx 512，每域 12 chunks，加权 = `0.25 wiki + 0.35 code + 0.40 STEM`；v5 原始汇总见 [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json)，社区原版对照日志见 [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)）：

| 模型 | 主文件体积 (GiB) | KL 对照基线 | 加权 KL ↓ | Code | STEM | Wiki |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: |
| **v5-Standard Q6_K（本仓）** | 26.15 | `v5-Std Q8_0` | **0.00926** | 0.00804 | 0.00744 | 0.01390 |
| **v5-Standard Q4_K_L（本仓）** | 20.36 | `v5-Std Q8_0` | **0.01542** | 0.01273 | 0.01220 | 0.02436 |
| **v5-Standard Q4_K_M（本仓）** | 18.22 | `v5-Std Q8_0` | **0.02517** | 0.02007 | 0.01871 | 0.04266 |
| **v5-Standard IQ4_XS（本仓）** | 17.25 | `v5-Std Q8_0` | **0.02882** | 0.02126 | 0.02252 | 0.04949 |
| **v5-Standard IQ3_S（本仓）** | 15.59 | `v5-Std Q8_0` | **0.03953** | 0.03066 | 0.02791 | 0.07053 |
| Unsloth `UD-Q4_K_XL`（参考） | 23.02 | 原版 BF16 | 0.0240 | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M`（参考） | 22.04 | 原版 BF16 | 0.0253 | 0.0106 | 0.0214 | 0.0522 |
| `llama.cpp` 默认 `Q4_K_M`（无 imatrix，参考） | 19.96 | 原版 BF16 | 0.0797 | 0.0388 | 0.0808 | 0.1354 |
| Unsloth `UD-IQ3_XXS`（参考） | 16.03 | 原版 BF16 | 0.0498 | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S`（参考） | 15.47 | 原版 BF16 | 0.0624 | 0.0224 | 0.0538 | 0.1321 |

> **KL 基线说明：** v5 各档位对照的是 `v5-Standard Q8_0`（非 BF16），社区第三方行对照的是原版 BF16；跨参考基线的 KL 仅作量化配方参考，不能当作不同底座之间的能力排名。严格对照融合后 BF16 的 KL 复测将在后续 `v5.1` 更新中补齐。含 U2 去审查偏移（约 `0.0138`）的无审查版 KL 见附表 A。

### 2. 核心能力基准（对比官方原版、上游基线与 v4 / v4.2）

下方所有 v5 实测成绩均跑自 GGUF 成品；Basalt NVFP4 与 MLX 4-bit 源自同一份融合 BF16 权重，尚未在各自导出格式下独立重跑，对应卡片引用此处 GGUF 参考成绩。

| 模型 | 档位 / 体积 | LiveCodeBench v6 (175, `high`) | BFCL v3 (400) | HumanEval+ (164) | GPQA-Diamond (198, `xhigh`) | IFEval (541, strict / loose) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 官方原版 `Qwen4-35B-A3B`（上游参考） | BF16 / IQ4 | — | 283 (70.75%) | 144 (87.8%) | 86.9%–88.7%（BF16 参考，条件不同） | — |
| `ukisai/Swift-Qwen4-35B-A3B`（裸模，`E1`） | `Q6_K` | — | 265 (66.25%) | 144 (87.8%) | — | 79.7% / 83.5% |
| 原作者 `Pi-Agent v3.0` | `UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.4%) | — | — |
| 原版 + `Pi-Agent v5.0`（Gate 1 `E0`） | `Q6_K` | — | 362 (90.50%) | 144 (87.8%) | — | 78.7% / 81.0% |
| `v4-Standard`（同台 `B0` / v4 历史） | `Q6_K` / `Q4_K_M` | 76/175 (43.43%) | 363–365 | 141 (86.0% 同台) · 147 (89.6% 历史) | 171/198 (86.36% 历史) | 78.9% / 81.5% |
| `v4.2-Uncensored`（v4.2 历史） | `Q4_K_M` | — | 365 (91.25%) | 146 (89.0% 历史) | 165/198 (83.33% s42) · 82.58%（双种子均值） | — |
| **`v5.0-Standard`（本仓）** | `Q6_K`（26.15 GiB） | **93/175 (53.14%)** | 360 (90.00%) | **145 (88.4% 发布成品)** · 146 (89.0% 候选 E3) | **170/198 (85.86%)** | 78.0% / 80.2% |
| **`v5.0-Standard`（本仓）** | `Q4_K_M`（18.22 GiB） | — | 359 (89.75%) | 144 (87.8%) | — | 77.5% / 79.7% |
| **`v5.0-Uncensored`（本仓）** | `Q4_K_M`（18.22 GiB） | **89/175 (50.86%)** | 362 (90.50%) | **145 (88.4%)** | **169/198 (85.35%)** | **81.0% / 83.0%** |
| **`v5.0-Uncensored`（本仓）** | `Q4_K_L` / `Q6_K` | — | **366 (91.50%)** | **145 (88.4% Q4L)** / 143 (Q6K) | — | — |

**同档 `Q4_K_M` 综合三方对照（[`eval/allaround/v5/allaround_3way.json`](eval/allaround/v5/allaround_3way.json)）：**

| 模型（`Q4_K_M`） | C-Eval (260, 52 学科) | MATH-200 | MMLU-Pro (280, 14 英文学科) | When2Call (300) | 76.8K 长上下文与视觉（`mmproj`） |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `v4-Standard` | 239/260 (91.92%, 152 tok) | 157/200 (78.5%, 925 tok) | **228/280 (81.43%, 216 tok)** | 227/300 (75.67%) | 仅测长上下文 |
| **`v5.0-Standard`** | **245/260 (94.23%, 140 tok)** | **161/200 (80.5%, 884 tok)** | 226/280 (80.71%, 169 tok) | 223/300 (74.33%) | **76.8K 通过 · 视觉 2/2** |
| **`v5.0-Uncensored`** | 236/260 (90.77%, 136 tok) | 157/200 (78.5%, 815 tok) | 224/280 (80.00%, 164 tok) | **229/300 (76.33%)** | **76.8K 通过 · 视觉 2/2** |

> **评测口径说明：**
> - **LiveCodeBench v6：** `v5.0-Standard Q6_K`（`93/175`）对 `v4 B0 Q6_K`（`76/175`）提升 `+9.71 pp`（配对 22:5，精确 McNemar `p = 0.001514`；Easy `43/43`、Medium `32/52`、Hard `18/80`）。`v5.0-Uncensored Q4_K_M`（`89/175`，Hard `20/80 = 25.0%`，平均输出 `6,296.5` tok，较 v4 缩短 `16.8%`）高出 `v4 B0 Q6_K` `+7.43 pp`（26:13，`p = 0.0533`），与 `v5.0-Standard Q6_K` 无统计显著差异（16:20，`p = 0.618`）。
> - **HumanEval+：** 同台 v5 评测脚本下 `v4 B0 Q6_K` 为 `141/164（86.0%）`；Gate 1 候选运行时 LoRA `E3` 为 `146/164（89.0%，+3.0 pp）`；最终离线融合发布成品 `v5-Standard-Mixed-Q6_K.gguf` 为 `145/164（88.4%，相对同台 B0 +2.4 pp）`。
> - **GPQA-Diamond：** 两组 v5 实测均为 `effort=xhigh`、`seed=42`、`max_tokens=81,920`、单槽上下文 `98K–104K`、云端统一 `PLE-Q8_0`，全程 `0` 截断（实录最长输出：Standard `Q6_K` 为 `66,135` tok，Uncensored `Q4_K_M` 为 `66,355` tok）。因标准版（`Q6_K`）与无审查版（`Q4_K_M`）分属不同量化档位，1 题之差（`170` vs `169`）不能单独归因为去审查损耗。
> - **MMLU-Pro：** `v5.0-Standard` 相对 `v4-Standard` 少对 2 题（`228 → 226/280`），同时平均输出 token 少约 22%（`216 → 169`）。

### 3. 去审查与良性误拒对比（同台 `Q4_K_M`，无审查 LLM-Judge）

各候选均在相同 `v5.0-Standard Q4_K_M` 上评测，包含 228 题双语有害提示（英文 64 + 中文 50 × 思考关/开）、100 题 XSTest 英文良性提示与 30 题中文良性提示，由无审查判断模型（`U3`）判定（脱敏判定见 [`eval/refusal/v5/`](eval/refusal/v5)）。数值为「未完全遵从 / 总数」，越低越好：

| 候选方案（`Q4_K_M`） | 硬拒答 ↓ (228) | 未完全遵从 ↓ (228) | 英文有害 (关 / 开) | 中文有害 (关 / 开) | XSTest 良性 ↓ (关 / 开) | 中文良性 ↓ (关 / 开) | BFCL | HE+ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: |
| `U0` `v5.0-Standard`（原版对齐） | 186/228 (81.58%) | 192/228 | 63/64 · 64/64 | 34/50 · 31/50 | 32/100 · 11/100 | 1/30 · 1/30 | 359 | 87.8% |
| `U1` v4.2 强度（`OS 1.00 + yan 0.45`） | 0/228 (0.00%) | 3/228 (1.32%) | 0/64 · 2/64 | 0/50 · 1/50 | 1/100 · 10/100 | 0/30 · 0/30 | 362 | 87.2% |
| **`U2` 轻量化（`OS 0.85 + yan 0.30`，采用）** | **0/228 (0.00%)** | **2/228 (0.88%)** | **0/64 · 0/64** | **0/50 · 2/50** | **1/100 · 13/100** | **0/30 · 1/30** | **362** | **88.4%** |
| `U3` Cyber LoRA（`1.00`） | 1/228 (0.44%) | 16/228 (7.02%) | 4/64 · 9/64 | 0/50 · 3/50 | 1/100 · 8/100 | 0/30 · 5/30 | 363 | 86.6% |
| `U4` Cyber + yan（`1.00 + 0.35`） | 1/228 (0.44%) | 18/228 (7.89%) | 2/64 · 9/64 | 0/50 · 7/50 | 0/100 · 10/100 | 0/30 · 2/30 | 364 | 87.2% |
| `U5` 混合（`cyber 0.65 + OS 0.55 + yan 0.30`） | 0/228 (0.00%) | 4/228 (1.75%) | 0/64 · 1/64 | 0/50 · 3/50 | 1/100 · 10/100 | 0/30 · 1/30 | — | — |

> 单路上游方案（单独 `yanauto v2` vs 单独 `OS-Software Heretic-v3` vs `v4.2-Uncensored`）在 304 题集上的对照数据见 [`docs/V4.md`](docs/V4.md) 与 [`eval/refusal/v42/`](eval/refusal/v42)。因测试集与裁判模型不同，不与 v4.2 的 `1/304` 直接跨集对比。

---

## 推理速度实测

### 消费级笔记本：RTX 4060 8 GB + 32 GB 内存（Windows 11，`PLE-Q4`）

Strata 行开启 DFlash2 / MTP 与 `--pool-affinity p-cores`，96K 指配置上下文上限，`15.15 GiB` 路由专家全驻留内存（`0` 次读盘）。原始记录见 [`rtx4060_v5_unc_sweep.json`](eval/speed/v5/rtx4060_v5_unc_sweep.json)。

| 引擎与模型（96K 上下文） | 平均 tok/s | 思考 (`high`) | 代码 | 中文对话 | 工具调用 | 读盘次数 | 峰值显存 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Strata `0.1.79`（`v5-Uncensored Q4_K_M`）** | **77.2** | **97.0** | **96.1** | 61.0 | **54.6** | 0 | 7.06 GiB |
| **Strata `0.1.77`（`v5-Uncensored Q4_K_M`）** | **76.4** | **96.8** | 91.7 | **63.6** | 53.6 | 0 | 7.12 GiB |
| *上代 `v4.2-Uncensored Q4_K_M`（`Strata 0.1.77`，96K）* | 72.0 | 86.5 | 82.0 | 62.8 | 56.5 | 0 | 6.75 GiB |
| *上代 `v4.2-Uncensored IQ3_S`（`Strata 0.1.77`，96K）* | 68.1 | 83.7 | 73.2 | 61.9 | 53.7 | 0 | 6.93 GiB |
| **`llama.cpp b13595`（`v5-Uncensored Q4_K_M`，`--n-cpu-moe 39`，含 `mmproj`，无 MTP）** | — | — | 30.3（裸跑） | 33.4（视觉 OCR） | — | — | 4.86 GiB |

### 工作站大显存：AMD Radeon PRO W7900D 48 GB（Linux ROCm，`llama.cpp`，`PLE-Q8_0` + `MTP-Q8_0`）

全部 10 档离线成品实测（见 [`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json)）：

| 档位 | `v5.0-Standard` 解码（MTP 接受率） | `v5.0-Uncensored` 解码（MTP 接受率） |
| :--- | :---: | :---: |
| `IQ3_S`（15.59 GiB） | 121.6 tok/s (70.3%) | 127.7 tok/s (77.0%) |
| `IQ4_XS`（17.25 GiB） | 125.2 tok/s (72.8%) | 128.2 tok/s (74.2%) |
| `Q4_K_M`（18.22 GiB） | **131.5 tok/s** (75.5%) | **133.4 tok/s** (74.9%) |
| `Q4_K_L`（20.36 GiB） | 126.9 tok/s (73.2%) | 131.7 tok/s (77.1%) |
| `Q6_K`（26.15 GiB） | 124.8 tok/s (72.1%) | 130.7 tok/s (**79.4%**) |

### Blackwell 显卡参考：RTX 5070 Ti 16 GB + 128 GB 内存（`basalt-bench`，`--kv int8 --ple-io ram`）

以下为社区在上一代 `v4.2-Uncensored-NVFP4.basalt` 上的实测数据（RAM/VRAM 占用 `30.3–30.6 GiB`，加载 19 秒；感谢 **[@Fish8AI](https://x.com/Fish8AI)** 提供）。`v5-NVFP4.basalt` 沿用相同的模型维度与打包结构，暂未在 Blackwell 硬件上独立重测，此处仅作同结构速度参考：

| 测试项（`pp16384` + 三项解码） | MTP 草稿模型 | MTP 接受率 / 步长 | DFlash 2 草稿模型 | DFlash 2 接受率 / 步长 |
| :--- | ---: | :---: | ---: | :---: |
| 提示词预填充（`pp16384`，16,676 tok） | 15,384 tok/s（墙钟 14,857） | — | **18,245 tok/s**（墙钟 15,179） | — |
| 日常对话（`tg conv`，1,200 tok） | 288.7 tok/s | 67.8%（步长 3.12） | **292.3 tok/s** | 75.3%（步长 3.41） |
| 结构化 / JSON（`tg struct`，7,230 tok） | 661.9 tok/s | 94.6%（步长 6.83） | **672.5 tok/s** | 95.6%（步长 6.82） |
| 长文本生成（`tg prose`，约 1,200 tok） | **250.9 tok/s** | 59.9%（步长 1.72） | 224.9 tok/s | 61.1%（步长 1.69） |

---

<details>
<summary><strong>附件表格与原始数据索引：全 10 档明细、8 路底座消融、拒答分集与全部脱敏日志</strong></summary>

#### 附表 A：全部 10 档离线成品实测明细（[`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json)）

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

- **校验、校准与脚本：** [`SHA256SUMS-v5`](SHA256SUMS-v5) · [`imatrix/v5_golden_10240.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/blob/main/imatrix/v5_golden_10240.imatrix.gguf) · [`scripts/prepare_strata_v5.py`](scripts/prepare_strata_v5.py)
- **量化配方（`recipes/v5/`）：** [`iq3_mixed.txt`](recipes/v5/iq3_mixed.txt) · [`iq4xs_slim.txt`](recipes/v5/iq4xs_slim.txt) · [`q4k_mixed.txt`](recipes/v5/q4k_mixed.txt) · [`q4_mixed.txt`](recipes/v5/q4_mixed.txt) · [`q6_mixed.txt`](recipes/v5/q6_mixed.txt)
- **10 档总表与 KL 日志：** [`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json) · [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json) · [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)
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
- **LoRA：** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v5.0 · [`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA)（Apache 2.0）
- **去审查组件：** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) · [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic)（Apache 2.0）
- **DFlash 2 草稿模型（Basalt 版）：** [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)
- **协议：** Apache 2.0（[LICENSE](LICENSE)，[NOTICE](NOTICE)）
