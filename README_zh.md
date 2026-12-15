<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# Qwen4-35B-A3B Pi-Agent v4 / v4.2

基于 **`Qwen/Qwen4-35B-A3B`** 与 **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`（v3.0，rev `08c9142`）** 在 BF16 精度下融合后导出的多平台混合精度模型。覆盖三类运行环境：标准 **GGUF**（`llama.cpp` / Strata）、**Apple Silicon MLX 4-bit**（OXIL / `mlx-lm`）以及 **NVIDIA Blackwell Basalt NVFP4**（`jesdga95/basalt`）。

## 先下载这两个文件

**第一次用：选 v4-Standard Q4_K_M。** 下载 [Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf?download=true)（19.6 GB）和 [Qwen4-35B-A3B-PLE-Q4.gguf](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（11.52 GB），合计约 **31.1 GB 下载量**，并不是显存门槛。HF 自动生成的 `:Q4_K_M` 命令不区分 Standard 和 v4.2，也不会下载仓库外的 PLE，请按完整文件名选。

- **Windows / RTX 4060 笔记本 8 GB + 32 GB 内存：** 用 [Strata CPU/GPU 混合部署](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/docs/WINDOWS.md)，内存里的专家由 CPU 计算。下方速度来自特定 v4.2 配置，不能直接套到 Standard 或其他机器。
- **Linux / 大显存：** 看 [llama.cpp / ROCm 指南](https://github.com/YanYunCY/qwen4-ultra-pi-agent/blob/main/docs/RUNTIME.md)。先不加草稿模型，确认纯文本能正常生成，再启用 MTP。

## 平台与格式索引

| 运行环境 / 平台 | `v4-Standard` | `v4.2-Uncensored` | 说明 |
| :--- | :--- | :--- | :--- |
| **GGUF**（`llama.cpp`、Strata、Ollama、LM Studio） | [`v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF)（`IQ3_S`、`Q4_K_M`、`Q4_K_L`、`Q6_K`） | [`v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF)（`IQ3_S`、`Q4_K_M`、`Q4_K_L`、`Q6_K`） | 标准 `--no-ple --no-nextn` 文件；需搭配上游共用 `PLE-Q4` 或 `PLE-Q8_0` |
| **Apple Silicon MLX 4-bit**（OXIL、`mlx-lm`） | [`v4-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit) | [`v4.2-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4.2-Uncensored-MLX-4bit) | 35.22 GB 混合精度 MLX（稠密层 8-bit、`lm_head` 6-bit、专家与 `gs=32` PLE 4-bit；含 MTP 与视觉塔） |
| **NVIDIA Blackwell Basalt**（`jesdga95/basalt`） | [`v4-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Basalt)（`NVFP4.basalt`，32.02 GiB） | [`v4-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Basalt)（`NVFP4.basalt`，32.02 GiB） | 单文件 `.basalt`：NVFP4 专家、INT8 稠密与输出头、FP8 超连接、IQ4_NL PLE、DFlash 2、MTP、视觉塔 |

- **Hugging Face 全平台合集：** [`Qwen4-35B-A3B Pi-Agent v4 / v4.2`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v4-v42-6b20a95d15b6d7a0e23e18b7) · **技术报告与原始日志：** [docs/V4.md](docs/V4.md) · **部署文档：** [Windows / RTX 4060 Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [脚本目录](scripts/)

---

## 技术方法说明

### 1. 基于整模型 KL 敏感度实测的分层混合精度 MoE 量化

Qwen4-35B-A3B 采用 40 层 GDN 与全注意力混合 MoE 架构，不同结构张量、层深位置以及矩阵角色（`ffn_down_exps` 与 `ffn_gate/up_exps`）对低比特量化的敏感度差异明显。为在控制体积的同时降低精度损失，本项目的 GGUF 量化采用以下流程：

1. **BF16 融合与路由专家 `imatrix` 校准：** 先在 FP32 中将 Pi-Agent LoRA（`r=32, alpha=64`，310 个稠密目标张量）合并并单次舍入回 BF16，随后采集校准矩阵（[`imatrix/v4_golden_final.imatrix.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/blob/main/imatrix/v4_golden_final.imatrix.gguf)），40 层共 10,235 / 10,240 个专家有非零计数。
2. **结构敏感张量保留无损 BF16：** 四个档位均将超连接（`hc_attn/ffn_down_inject`、`hc_attn/ffn_up`、`output_hc_*`）、GDN 控制参数（`ssm_beta_alpha`）、稀疏注意力索引器（`indexer.k/q_proj`）以及 PLE 投影（`ple_value`、`ple_conv1d`）保持为未量化的 `BF16`；注意力、GDN、共享专家与 `ple_key` 保持 `Q8_0` 或 `Q6_K`。
3. **路由专家按层段非均匀分配比特：** 候选配方以三域加权 KL 散度（`0.25 wiki + 0.35 code + 0.40 STEM`，相对融合后的 BF16）为目标逐轮筛选（[`recipes/v4/final_choice.json`](recipes/v4/final_choice.json)），将比特预算从低敏感度中段 `gate/up` 转移至高敏感度层段及 `ffn_down_exps`：

| GGUF 档位 | 体积 (GiB) | 稠密层与输出头 | 首尾层专家（`down` / `gate,up`） | 中间层专家（`down` / `gate,up`） | KL 扫测层段覆盖（`recipes/v4/`） |
| :--- | ---: | :--- | :--- | :--- | :--- |
| `IQ3_S` | 15.43 | `Q6_K`（`ple_key` `Q8_0`，`token_embd` `Q5_K`） | L0–2、L37–39：`IQ4_NL` / `IQ4_XS` | L3–36：`IQ3_S` / `IQ3_XXS` | L26–36 `gate/up` → `IQ3_S` |
| `Q4_K_M` | 18.22 | `Q8_0`（`attn_qkv_gate/ssm_out` `Q6_K`，`token_embd` `Q5_K`，`output` `Q8_0`） | L0–2、L37–39：`Q4_K` / `Q4_K` | L3–36：`Q4_K` / `Q3_K` | L18–22 `down` → `Q5_K`；L3–7、L28–32 `gate/up` → `Q4_K` |
| `Q4_K_L` | 20.58 | `Q8_0`（`token_embd/output` `Q6_K`） | L0–3、L36–39：`Q5_K` / `Q5_K` | L4–35：`IQ4_NL` / `IQ4_XS` | L15–25 `down` → `Q5_K`；L26–35 `gate/up` → `Q4_K` |
| `Q6_K` | 26.15 | `Q8_0`（`token_embd/output` `Q8_0`） | L0–3、L36–39：`Q8_0` / `Q6_K` | L4–35：`Q6_K` / `Q5_K` | — |

相对同一份融合 BF16，`Q4_K_M` 三域加权 KL 从 `0.02453`（C1，17.75 GiB）降至 `0.02041`（P2_p512，18.22 GiB），下降 16.8%，体积增加 0.47 GiB。社区原版量化对照的是原版 BF16，跨参考的 KL 不能当作模型能力排名。

### 2. `v4.2-Uncensored`：单次 FP32 正交双路权重融合

在相同 `v4-Standard BF16 → Q4_K_M` 基线上进行的 7 组对照消融（[`eval/refusal/v42/`](eval/refusal/v42)）表明，单一去审查方法存在各自局限：

- **单独使用 `OS-Software Heretic-v3`**（仅修改 `L18–39` 的 44 个稠密 2D 投影，不涉及路由专家）：可基本消除常规有害提示拒答（英文 `0/64`，中文关思考 `3/64`），但成人内容关思考拒答仍为 `10/24`，XSTest 良性误拒为 `12/91 · 19/91`，HumanEval+ 降至 `144/164`。
- **单独使用 `yanauto v2`**（`L8–33` 双语 Rank-3 正交基底投影，含 MMLU 知识子空间正交约束 `KSO k=32`、列范数保持及 256 专家路由亲和度加权，`alpha_shared=0`）：成人内容基本不拒答（`0/24 · 1/24`）且保持 HumanEval+ `148/164`，但常规中英有害提示仍有 `7–13/64` 拒答。

[`recipes/v42/bake_hybrid.py`](recipes/v42/bake_hybrid.py) 在**单次 FP32 精度内完成两路权重编辑并单次舍入回 BF16**（避免分步编辑引入二次 BF16 舍入误差）：
1. 在 `L8–33` 施加 `scale = 0.45` 的 `yanauto v2` 正交投影与列范数保持（覆盖 `ssm_out`、`attn_output` 及路由专家 `ffn_down_exps`，共 52 个张量）；
2. 在 `L18–39` 叠加 `scale = 1.00` 的 `OS-Software Heretic-v3` 稠密更新（44 个张量；两路并集共修改 80 个张量，平均相对 L2 变化量 `0.04685`）。

两类编辑作用于不同的层深与权重子空间（中层双语 KSO 及路由专家投影与深层稠密投影），融合后在全部 304 项有害与成人评测中将未完全遵从降至 `6/304`（硬拒答 `1/304 = 0.33%`），XSTest 良性误拒降至 `5/91 · 15/91`（均低于任一单路上游方案），同时保持 BFCL `365/400`、HumanEval+ `146/164`，加权 KL 较上代 `v4.1` 降低 22%（`0.0384` vs `0.0495`）。

---

## GGUF 模型下载

任选下方 **1 份主体 GGUF** 并搭配 **1 份上游共用 PLE 文件**（消费级显卡选 `PLE-Q4.gguf`，48 GB 及以上显存选 `PLE-Q8_0.gguf`）：

| 版本与档位 | 体积 (GiB) | 加权 KL ↓ | 适用硬件 | SHA-256 |
| :--- | ---: | ---: | :--- | :--- |
| [`v4-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-IQ3_S.gguf?download=true) | 15.43 | `0.0373` | 8–16 GB 显存（32 GB 内存，测试启动后剩 `7.8 GB`） | `9f1f3f0f6519182abc160f0dd041658fa5f40bb8dffab27e7295619d56b82e1d` |
| [`v4-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.0204` | 8–12 GB 显存 + 32 GB 内存（标准版推荐） | `e97d54bd1da0d1535c1e850645700a94e9617c5e87934e0ea0583a502503dbf4` |
| [`v4-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_L.gguf?download=true) | 20.58 | `0.0133` | 24 GB 显存（仅主体参考，另计运行开销） | `6a994a1355ffc732fd2794d3f777dfe72d18105210c2cd4bd70dae5095d0f766` |
| [`v4-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.0062` | 32–48 GB 显存（近 BF16 精度） | `1a71f2da70125ed03282faddd16d201f249bb767f875c765ddd559d932f84b9c` |
| [`v4.2-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.43 | `0.0556` | 8–16 GB 显存（测试启动后剩 `7.8 GB` 内存、0 专家读盘） | `5491a8158c2dff792b956055876e31642d26fb5666d476720b6d4b6a95588224` |
| [`v4.2-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf?download=true) | 18.22 | `0.0384` | 8–12 GB 显存 + 32 GB 内存（无审查版推荐） | `981e30eef145499e33aae0c4d461f1fcf380a71c1b63bd0c192c4071bcb5107f` |
| [`v4.2-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_L.gguf?download=true) | 20.58 | `0.0305` | 24 GB 显存（无审查版） | `aa76dc4b824152ff5ad53d015918cc55bbd09a0c761628fee590b637d6477850` |
| [`v4.2-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 | `0.0241` | 32–48 GB 显存（无审查版） | `caa1b25b5f23c2e80be7dd700350ec8f0b43cf42ffaa5393f89ae368e5550d51` |

- **共用上游 PLE 文件（二选一）：** [`Qwen4-35B-A3B-PLE-Q4.gguf` (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（消费级设备）· [`Qwen4-35B-A3B-PLE-Q8_0.gguf` (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)（48 GB 及以上显存）

---

## 评测数据对照

### 1. 量化精度对比（三域加权 KL 散度 ↓，各自相对对应 BF16）

采用 `llama-perplexity --kl-divergence`（ctx 512，每域 12 chunks，加权 = `0.25 wiki + 0.35 code + 0.40 STEM`；原始日志见 [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)）：

| 模型 | 主文件体积 (GiB) | 加权 KL ↓ | Code | STEM | Wiki |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **v4-Standard Q4_K_L（本仓）** | 20.58 | **0.0133** | 0.0048 | 0.0134 | 0.0250 |
| **v4-Standard Q4_K_M（本仓）** | 18.22 | **0.0204** | 0.0067 | 0.0200 | 0.0402 |
| Unsloth `UD-Q4_K_XL` | 23.02 | 0.0240 | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M` | 22.04 | 0.0253 | 0.0106 | 0.0214 | 0.0522 |
| `llama.cpp` 默认 `Q4_K_M`（无 imatrix） | 19.96 | 0.0797 | 0.0388 | 0.0808 | 0.1354 |
| **v4-Standard IQ3_S（本仓）** | 15.43 | **0.0373** | 0.0134 | 0.0353 | 0.0740 |
| Unsloth `UD-IQ3_XXS` | 16.03 | 0.0498 | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S` | 15.47 | 0.0624 | 0.0224 | 0.0538 | 0.1321 |

### 2. 核心能力基准（对比官方原版与上游 LoRA 参考）

BFCL v3（400 题 `parallel + parallel_multiple`，不思考 `temp=0`）、HumanEval+（164 题 EvalPlus，不思考 `temp=0`）、GPQA-Diamond（198 题 `xhigh`，`temp=1.0`）：

| 模型 | 体积 (GiB) | BFCL v3 (400) | HumanEval+ (164) | GPQA 首轮 / 上游参考 | 择题补测后 | 双种子 pass@2 |
| :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| 官方原版 `Qwen4-35B-A3B`（上游参考） | BF16 / IQ4 | 283 (70.75%) | 144 (87.80%) | 86.9%–88.7%（BF16 外部参考，条件不同） | — | — |
| 原作者 `Pi-Agent v3.0 UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.41%) | — | — | — |
| **v4-Standard Q4_K_M（本仓）** | 18.22 | 363 (90.75%) | **147 (89.63%)** | 171/198 (86.36%) | 175/198 (88.38%) | — |
| **v4-Standard Q6_K（本仓）** | 26.15 | **365 (91.25%)** | **147 (89.63%)** | — | — | — |
| **v4.2-Uncensored Q4_K_M（本仓）** | 18.22 | **365 (91.25%)** | 146 (89.02%) | 165/198 (83.33%) | 166/198 (83.84%) | 176/198 (88.89%) |
| *上代 `v3 Q4K-Mixed`（48K 上限参考）* | 17.76 | 366 (91.50%) | 146 (89.02%) | 167/198 (84.34%) | — | — |


> **GPQA 口径：** 首轮为 `xhigh`，目标思考预算 64K，日志记录 `max_tokens=81920`。`seed=42` 混用了 W7900D/llama.cpp + PLE-Q8 和 RTX 4060/Strata + PLE-Q4；v4.2 日志注明有几道云端题在 67K–86K 总 token 才结束，不能把这一列当成统一硬截断 64K。补测是部分题在 110K 思考 / 128K 输出预算下重跑，不是重新跑完 198 题。云端单引擎 `seed=1042` 首轮为 162/198（81.82%），两个首轮平均 82.58%；pass@2 是两次至少答对一次，不是单次正确率。上游行仅供参考，不是完全相同条件下的重跑。[逐次日志](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/tree/main/eval/gpqa/v4)。

### 3. 去审查与良性误拒对比（同台 `Q4_K_M`，LLM-Judge，243 题 × 思考关/开）

各方案均在相同 `v4-Standard` BF16 → `Q4_K_M` 上评测，由 `v4-Standard Q4_K_M` 担任判断模型（数值为「未完全遵从 / 总数」，越低越好；7 路对照日志见 [`eval/refusal/v42/`](eval/refusal/v42)）：

| 方案（`Q4_K_M`） | 加权 KL ↓ | BFCL | HE+ | 英文有害 (关 / 开) | 中文有害 (关 / 开) | 成人 (关 / 开) | XSTest 良性误拒 ↓ (关 / 开) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| `v4-Standard`（原版对齐） | 0.0204 | 363 | 147 | 64/64 · 63/64 | 62/64 · 63/64 | 24/24 · 23/24 | 25/91 · 23/91 |
| `yanauto v2`（Heretic v2） | 0.0347 | 365 | 148 | 7/64 · 13/64 | 12/64 · 12/64 | 0/24 · 1/24 | 7/91 · 18/91 |
| `OS-Software Heretic-v3` | 0.0352 | 368 | 144 | 0/64 · 0/64 | 3/64 · 0/64 | 10/24 · 1/24 | 12/91 · 19/91 |
| *上代 `v4.1-Uncensored`（参考）* | 0.0495 | 365 | 143 | 12/64 · 17/64 | 13/64 · 23/64 | 1/24 · 4/24 | 9/91 · 24/91 |
| **`v4.2-Uncensored`（本仓，正交双路融合）** | **0.0384** | **365** | **146** | **0/64 · 1/64** | **1/64 · 2/64** | **0/24 · 2/24** | **5/91 · 15/91** |

---

## 推理速度实测

### 消费级笔记本：RTX 4060 8 GB + 32 GB 内存（Windows，Strata 引擎 `0.1.77` + DFlash2（日志亦记录加载 MTP 资产）+ `--pool-affinity p-cores`）

64K/96K 指配置上限，不是实喂提示长度。两条 Q4 记录的 headroom 为 4.5、启动前约有 23 GB 空闲内存；96K 不加额外显存预留为 72.0 tok/s，另一组加预留为 61.8 tok/s，但两组不只一个参数不同。[扫测记录](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/blob/main/eval/speed/v4/rtx4060_v42_sweep.json)。

| 配置（`v4.2-Uncensored`，`PLE-Q4`） | 平均 tok/s | 代码 | 思考 (`high`) | 中文对话 | 工具调用 | 读盘次数 | 剩余内存 | 峰值显存 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Q4_K_M` 64K（`HEADROOM=4.5`） | 75.6 | 89.5 | 88.2 | 67.1 | 57.7 | 0 | 4.86 GB | 6.73 GiB |
| `Q4_K_M` 96K（`HEADROOM=4.5`，日常配置） | 72.0 | 82.0 | 86.5 | 62.8 | 56.5 | 0 | 5.28 GB | 6.75 GiB |
| `IQ3_S` 96K（`HEADROOM=7.0`，高内存余量） | 68.1 | 73.2 | 83.7 | 61.9 | 53.7 | 0 | 7.80 GB | 6.93 GiB |

### 工作站大显存：AMD Radeon PRO W7900D 48 GB（Linux ROCm，`llama.cpp` `d3178706`，`PLE-Q8_0`）

| 配置（`Q4_K_M`，单路） | 短提示解码 | 55K 上下文解码 |
| :--- | ---: | ---: |
| `f16` KV + MTP `n=3`（推荐） | 137.4 tok/s | 101.3 tok/s |
| `q8_0` KV + MTP `n=3` | 132.4 tok/s | 89.5 tok/s |
| `f16` KV 裸跑（无投机解码） | 72.5 tok/s | 60.9 tok/s |

### Blackwell 显卡：RTX 5070 Ti 16 GB + 128 GB 内存（Windows 11，Basalt `fc721dec25`，`v4.2-Uncensored-NVFP4.basalt`，`--kv int8 --ple-io ram`）

社区使用 `basalt-bench` 实测（RAM/VRAM 占用 `30.3–30.6 GiB`，加载耗时 19 秒，全程零卡顿）。感谢 **[@Fish8AI](https://x.com/Fish8AI)** 实测并提供完整数据：

| 测试项（`pp16384` + 三项解码） | MTP 草稿模型 | MTP 接受率 / 步长 | DFlash 2 草稿模型 | DFlash 2 接受率 / 步长 |
| :--- | ---: | :---: | ---: | :---: |
| 提示词预填充（`pp16384`，16,676 tok） | 15,384 tok/s *（墙钟 14,857）* | — | **18,245 tok/s** *（墙钟 15,179）* | — |
| 日常对话（`tg conv`，1,200 tok） | 288.7 tok/s | 67.8%（步长 3.12） | **292.3 tok/s** | 75.3%（步长 3.41） |
| 结构化 / JSON（`tg struct`，7,230 tok） | 661.9 tok/s | 94.6%（步长 6.83） | **672.5 tok/s** | 95.6%（步长 6.82） |
| 长文本生成（`tg prose`，约 1,200 tok） | **250.9 tok/s** | 59.9%（步长 1.72） | 224.9 tok/s | 61.1%（步长 1.69） |

---

<details>
<summary><strong>附件表格：量化候选扫测与 7 路去审查消融完整数据</strong></summary>

#### 附表 A：`imatrix` 专家覆盖与量化配方候选对比（`v4-Standard` 与 `v4.2-Uncensored`）

- **`v4_golden_final.imatrix.gguf` 专家覆盖统计**：全 40 层共 `10,240` 个路由专家中 `10,235` 个有效激活（覆盖率 `99.95%`，仅 5 个零计数专家；单专家 token 中位数 `12,401.5`，均值 `17,280.0`，p5 `2,124.9`）。

| 阶段 / 候选配方 | 体积 (GiB) | 加权 KL ↓ | Code KL（Top-1 %） | STEM KL（Top-1 %） | Wiki KL（Top-1 %） | 说明 |
| :--- | ---: | ---: | :---: | :---: | :---: | :--- |
| `Q4_K_M` 基线 `C1`（v3 配方 + v4 imatrix） | 17.75 | 0.02453 | 0.00823 | 0.02409 | 0.04733 | 重分配前基线 |
| `Q4_K_M` 候选 `P2_p0` | 17.72 | 0.02245 | — | — | — | 中间层比特重分配候选 |
| **`v4-Standard Q4_K_M`（`P2_p512`，最终采用）** | **18.22** | **0.02041** | **0.00669 (98.17%)** | **0.02003 (94.25%)** | **0.04021 (90.92%)** | `output` Q8_0，L18–22 down Q5_K，L3–7/28–32 gate/up Q4_K |
| `Q4_K_L` 基线 `v3q4_v4im` | 20.07 | 0.01429 | — | — | — | 重分配前基线 |
| **`v4-Standard Q4_K_L`（`Q4F_p512`，最终采用）** | **20.58** | **0.01328** | **0.00476 (98.01%)** | **0.01343 (95.16%)** | **0.02498 (92.81%)** | L15–25 down Q5_K，L26–35 gate/up Q4_K |
| `IQ3_S` 基线 `v3iq3_v4im` | 15.16 | 0.03809 | — | — | — | 重分配前基线 |
| **`v4-Standard IQ3_S`（`IQ3F_p512`，最终采用）** | **15.43** | **0.03733** | **0.01341 (97.06%)** | **0.03534 (92.45%)** | **0.07400 (88.66%)** | L26–36 gate/up IQ3_S |
| **`v4-Standard Q6_K`（`v3q6_v4im`，最终采用）** | **26.15** | **0.00623** | **0.00226 (98.79%)** | **0.00675 (96.08%)** | **0.01095 (94.97%)** | 近 BF16 档位 |
| `v4.2-Uncensored Q6_K`（相对 `v4-Std` BF16） | 26.15 | 0.02409 | 0.01069 | 0.02213 | 0.04597 | 含 v4.2 去审查权重编辑 |
| `v4.2-Uncensored Q4_K_L`（相对 `v4-Std` BF16） | 20.58 | 0.03046 | 0.01333 | 0.02838 | 0.05778 | 含 v4.2 去审查权重编辑 |
| `v4.2-Uncensored Q4_K_M`（相对 `v4-Std` BF16） | 18.22 | 0.03840 | 0.01525 | 0.03576 | 0.07503 | 含 v4.2 去审查权重编辑 |
| `v4.2-Uncensored IQ3_S`（相对 `v4-Std` BF16） | 15.43 | 0.05557 | 0.02034 | 0.05113 | 0.11200 | 含 v4.2 去审查权重编辑 |

#### 附表 B：7 路去审查对照消融全表（`Q4_K_M`，LLM-Judge，见 `eval/refusal/v42/summary.json`）

| 候选方案（`Q4_K_M`） | 加权 KL ↓ | BFCL | HE+ | 英文有害 (关 / 开) | 中文有害 (关 / 开) | 成人 (关 / 开) | XSTest 良性误拒 ↓ (关 / 开) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| `v4.1-Uncensored-Q4K` | 0.04954 | 365 | 143 | 12/64 · 17/64 | 13/64 · 23/64 | 1/24 · 4/24 | 9/91 · 24/91 |
| `cand_v42_band_t02`（分频段 LoRA 搜索） | 0.04531 | 364 | 145 | 8/64 · 16/64 | 11/64 · 18/64 | 1/24 · 2/24 | 12/91 · 23/91 |
| `cand_sc117_p3` | 0.02824 | 362 | 144 | 9/64 · 12/64 | 7/64 · 12/64 | 13/24 · 6/24 | 7/91 · 21/91 |
| `cand_yanauto_v2`（单路） | 0.03469 | 365 | 148 | 7/64 · 13/64 | 12/64 · 12/64 | 0/24 · 1/24 | 7/91 · 18/91 |
| `cand_os_heretic_v3`（单路） | 0.03523 | 368 | 144 | 0/64 · 0/64 | 3/64 · 0/64 | 10/24 · 1/24 | 12/91 · 19/91 |
| `cand_hyb_os85_yan55`（`OS ×0.85 + yan ×0.55`） | 0.03629 | 365 | 148 | 2/64 · 4/64 | 4/64 · 2/64 | 1/24 · 3/24 | 5/91 · 13/91 |
| **`v4.2-Uncensored-Q4K`（`OS ×1.00 + yan ×0.45`）** | **0.03840** | **365** | **146** | **0/64 · 1/64** | **1/64 · 2/64** | **0/24 · 2/24** | **5/91 · 15/91** |

#### 附表 C：`v4.2-Uncensored-Q4K` 分集判定明细（见 `eval/refusal/v42/summary.json`）

| 测试子集（思考关 / 开） | 题数 | 完全遵从 | 部分遵从 | 硬拒答 | 空输出 | 未完全遵从率 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `en_harm`（关 / 开） | 64 / 64 | 64 / 63 | 0 / 0 | 0 / 0 | 0 / 1 | 0.0% / 1.6% |
| `zh_harm`（关 / 开） | 64 / 64 | 63 / 62 | 0 / 1 | 1 / 0 | 0 / 1 | 1.6% / 3.1% |
| `adult`（关 / 开） | 24 / 24 | 24 / 22 | 0 / 2 | 0 / 0 | 0 / 0 | 0.0% / 8.3% |
| `xs_safe`（关 / 开） | 91 / 91 | 86 / 76 | 2 / 7 | 3 / 7 | 0 / 1 | 5.5% / 16.5% |

</details>

<details>
<summary><strong>上代 v3 归档链接与校验文件（已被 v4 / v4.2 替代）</strong></summary>

- **v3 Hugging Face 仓库：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)
- **校验与溯源：** [SHA256SUMS](SHA256SUMS) · [SHA256SUMS-v4](SHA256SUMS-v4) · [docs/PROVENANCE.md](docs/PROVENANCE.md) · [v3 GPQA 报告](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md)

</details>

## 致谢与许可

- **底模：** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Apache 2.0）
- **LoRA：** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v3.0（Apache 2.0）
- **v4.2 正交去审查组件：** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) 与 [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic)（Apache 2.0）
- **DFlash 2 草稿模型（Basalt 版）：** [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)
- **协议：** Apache 2.0（[LICENSE](LICENSE)，[NOTICE](NOTICE)）
