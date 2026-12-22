<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# Qwen4-35B-A3B Pi-Agent v5.0 — Swift Edition

**严守真 3B 激活（`expert_used_count=8`）· 全系多模态视觉（GGUF `mmproj` + Basalt + MLX）· 5 档拆解 Gate/Up 混合精度 GGUF · Standard 与 Uncensored 双轨**

本项目现已原地升级并将全部 4 个 Hugging Face 仓库统一更名为 **`-v5-*`**（旧 `-v4-*` 链接自动永久 301 重定向，完整保留原下载量、点赞与不可变 `v4` 分支 + `legacy/v4/` 归档；旧版报告见 [`docs/V4.md`](docs/V4.md)）。本版将全量 33 分片新底座 **`ukisai/Swift-Qwen4-35B-A3B`** 与 **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`（v5.0，`7b44f1f1`，`r=8` 谱去噪）** 及 **`AtomicChat/Qwen4-35B-A3B-Pi-LoRA`（仅修改 L39 `q/v_proj` 2 个张量）** 在单次 FP32 内精准融合并单次舍入回 BF16（与上游基于官方原版底座的 Pi-Agent v5.0 权重不同）。

## 快速上手（下载清单）

1. **选 1 份主模型 GGUF**（推荐首选）：
   - **推荐主力 `Q4_K_M`（`18.22 GiB`，通吃 `llama.cpp` 与 Strata）：**[v5-Standard-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) · [v5-Uncensored-Mixed-Q4_K_M.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true)
   - **新增直瘦 1.0 GiB 4-bit（`17.25 GiB`，专供 `llama.cpp`）：**[v5-Standard-Mixed-IQ4_XS.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) · [v5-Uncensored-Mixed-IQ4_XS.gguf](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true)
2. **搭配 1 份上游共用 PLE 词表**（经校验 Stock 与 Swift 的 10 个 PLE 分片比特级完全相同）：
   - 消费级 PC：[Qwen4-35B-A3B-PLE-Q4.gguf（11.52 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)
   - 48 GB+ 大显存：[Qwen4-35B-A3B-PLE-Q8_0.gguf（21.76 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)
3. **可选多模态视觉编码器（标准版 / 无审查版共用同一份）**：
   - [mmproj-Qwen4-35B-A3B-v5-BF16.gguf（861 MiB）](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) — 启动 `llama-server` 加 `--mmproj` 即可看图。

## 平台与格式索引（v5.0）

| 运行环境 / 平台 | `v5.0-Standard` | `v5.0-Uncensored` | 说明 |
| :--- | :--- | :--- | :--- |
| **GGUF**（`llama.cpp`、Strata、Ollama、LM Studio） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（`IQ3_S`、`IQ4_XS`、`Q4_K_M`、`Q4_K_L`、`Q6_K`） | [`v5-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF)（`IQ3_S`、`IQ4_XS`、`Q4_K_M`、`Q4_K_L`、`Q6_K`） | 标准 `--no-ple --no-nextn` + 共享 `mmproj-BF16` 视觉 + `v5_golden_10240.imatrix` |
| **Apple Silicon MLX 4-bit**（OXIL、`mlx-lm`） | [`v5-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Standard-MLX-4bit) | [`v5-Uncensored-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Uncensored-MLX-4bit) | 官方 `mlx 0.33.0`，32.80 GiB（8 分片 / 3,259 张量）：8-bit 稠密、6-bit `lm_head`、4-bit 专家与 `gs=32` PLE + MTP + 27 层视觉塔 |
| **NVIDIA Blackwell Basalt**（`jesdga95/basalt`） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`31.90 GiB`） | [`v5-Basalt`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Basalt)（`31.90 GiB`） | GPU 列加权校准 NVFP4（`v5_expert_stats.npz`）、INT8 稠密/输出头、FP8 超连接、IQ4_NL PLE、DFlash 2、MTP、视觉塔 |

- **Hugging Face 全平台合集：** [`Qwen4-35B-A3B Pi-Agent v5.0 — Swift Edition`](https://huggingface.co/collections/Yanyun233/qwen4-35b-a3b-pi-agent-v50-swift-edition-6b20a95d15b6d7a0e23e18b7) · **v5.0 完整技术报告：** [docs/V5.md](docs/V5.md) · **旧版 v4 报告：** [docs/V4.md](docs/V4.md) · **部署指南：** [Windows / Strata](docs/WINDOWS.md) · [Linux / ROCm](docs/RUNTIME.md) · [v5 量化配方](recipes/v5/) · [脚本工具](scripts/)

---

## 技术方法说明（模型是怎么做的）

1. **阶段一：严守真 35B-A3B（`expert_used_count=8`）的 8 路底座 × 插件消融**：同台实测表明 `ukisai/Swift` 裸底座 BFCL 仅 `66.25%` 无法胜任 Agent，而官方原版 + `Pi-Agent v5.0` 速度慢（`101.2 t/s`）且缺乏 Swift 的编程/中文/数学跃升；单次 FP32 融合 `Swift` + `Pi-Agent v5.0 (r=8)` + `AtomicChat L39`（仅 2 个张量）使 LiveCodeBench v6 从 `76/175` 跃升至 **`93/175（+9.71 pp，McNemar p=0.0015）`**。
2. **阶段二：`v5.0-Uncensored` 轻手正交双路去审查（`U2`）与跨格式 0 比特校验**：将 `yanauto v2` 下调 33%（`0.45 → 0.30`）、`OS-Software Heretic-v3` 下调 15%（`1.00 → 0.85`），单次 FP32 融合 80 个张量；在为 Basalt / MLX 烘焙 HF Safetensors 时将全部 16 层 GDN `ssm_out` 的 32 头从 `llama.cpp` 的 `(2,16,128)` 逆重排回 HF `(16,2,128)`，逐元素比对达成 **`0 / 8,388,608` 比特误差**。
3. **阶段三：拆解 `Gate/Up` 的混合精度量化与 99.95% 覆盖率 `imatrix`**：全新防泄密 `v5_golden_10240.imatrix` 激活 **`30,705 / 30,720（99.95%）`** 路由专家槽位；超连接/GDN 控制项/索引器/PLE 投影全程 **`BF16` 无损**；分离 `gate` 与 `up` 位宽新增瘦身 1 GiB 的 **`IQ4_XS`（17.25 GiB）**，同时保持 `Q4_K_M` / `Q6_K` 为纯线性 K-quant 原生兼容 Strata。
4. **全系多模态视觉回归**：333 个 `model.visual.*` ViT 张量经校验与原版比特级一致，GGUF 共享 `mmproj-BF16`（861 MiB）+ Basalt NVFP4 + MLX 4-bit 全三端均完整支持视觉理解。

---

## 实测评测对比（`v5.0` vs `v4 / v4.2` 与上游）

> Basalt NVFP4 与 MLX 4-bit 源自同一份校验无误的 BF16 融合源权重，下表实测成绩均跑自 GGUF 成品。

| 评测维度 | `v4-Standard` | `v4.2-Uncensored` | **`v5.0-Standard`** | **`v5.0-Uncensored`** | 说明 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **LiveCodeBench v6** *(175 题，`high`)* | 43.43% *(76/175, Q6)* | — | **53.14% *(93/175, Q6)*** | **50.86% *(89/175, Q4K)*** | 标准版 **`+9.71 pp`**（`p=0.0015`）；无审查 Q4K **`+7.43 pp`** 超 v4 Q6（Hard 25.0%，思考短 `-16.8%`） |
| **HumanEval+** *(164 题，EvalPlus)* | 86.0% *(同台复测 Q6)* · 89.6% *(v4 历史)* | 89.0% *(v4 历史)* | **88.4% *(发布成品 Q6 / Q4L)*** · 89.0% *(Gate 1 候选 E3 运行时 LoRA)* | **88.4% *(发布成品 Q4K / Q4L)*** | 最终离线 Q6 相对同台 B0 **`+2.4 pp`**（145 vs 141）；Gate 1 运行时 LoRA 候选 E3 为 `89.0%`（`+3.0 pp`） |
| **C-Eval 中文 52 学科** *(260 题，Q4K)* | 91.92% *(152 tok)* | — | **94.23% *(140 tok)*** | 90.77% *(136 tok)* | **`+2.31 pp`** 且思考更精简 |
| **MATH-200 数学** *(200 题，Q4K)* | 78.5% *(925 tok)* | — | **80.5% *(884 tok)*** | 78.5% *(815 tok)* | **`+2.00 pp`** 且思考更短 |
| **GPQA-Diamond** *(198 题，`xhigh`，`max_tokens=81,920`，s42)* | 86.36% *(171，历史)* | 83.33% *(s42)* · 82.58% *(双种子均值)* | **85.86% *(170，Q6K，最长实录 66,135 tok，0 截断)*** | **85.35% *(169，Q4KM，最长实录 66,355 tok，0 截断)*** | 无审查相对 v4.2 同种子 `+2.02 pp`（相对双种子均值 `+2.77 pp`）；注标准版（`Q6_K`）与无审查（`Q4_K_M`）分属不同量化档 |
| **BFCL v3 并行工具** *(400 题)* | 90.75%–91.25% | 91.25% | **90.50%** *(IQ4_XS)* · 90.00% *(Q6)* | **91.50%** *(Q4L / Q6)* · 90.50% *(Q4K)* | 官方原版 `70.75%`，Swift 裸底座 `66.25%`，v5 全 10 档稳居 `89.5%–91.5%` |
| **When2Call 工具判断** *(300 题，Q4K)* | 75.67% | — | 74.33% | **76.33%** | 无审查版全场最高 |
| **MMLU-Pro 英文 14 学科** *(280 题，Q4K)* | 81.43% *(228/280，216 tok)* | — | 80.71% *(226/280，169 tok)* | 80.00% *(224/280，164 tok)* | 少对 2 题（228→226），平均输出 token 少约 22% |
| **IFEval 指令遵循** *(541 题，strict / loose，`thinking=none`)* | 78.9% / 81.5% *(Q6)* | — | 78.0% / 80.2% *(Q6)* · 77.5% / 79.7% *(Q4K)* | **81.0% / 83.0% *(Q4K)*** | 无审查版严格模式 **`+2.03 pp`** 反超 v4 Q6（单指令 86.2%） |
| **双语拒答擂台** *(228 有害，无审查 Judge)* | — | 1/304 *(0.33%，v4.2 集)* | 186/228 *(对齐基线)* | **0/228 (0.00%，99.12% 遵从)** | XSTest 良性误拒：1/100（思考关）、13/100（思考开） |
| **76.8K 长上下文三针 & 多模态视觉** | 仅长上下文 | 仅长上下文 | **76.8K PASS · 视觉 2/2** | **76.8K PASS · 视觉 2/2** | 最终 `Q4_K_M` + `mmproj` 实测通过 |
| **RTX 4060 8 GB 本地实测** *(Strata `0.1.79`，96K)* | — | 72.0 t/s 均值 *(96K)* | — | **77.2 t/s 均值 · 97.0 t/s 峰值** | 思考 `97.0` · 代码 `96.1` · 中文 `61.0` · 工具 `54.6` · `7.06 GiB` 显存 · `0` 读盘 |

## 全部 10 档 GGUF 零缺项实测总表（`v5.0`）

下表全部 10 档均在最终离线融合发布成品 GGUF 上同台实测（[`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json)）。KL 相对 **`v5-Standard Q8_0`** 实测（`ctx=512`，每域 12 块，加权 `0.25 wiki + 0.35 code + 0.40 STEM`；无审查版含 `~0.0138` U2 正交去审查意图偏移；不同底座 KL 不可与 v4 直接横比）。完整校验码见 [`SHA256SUMS-v5`](SHA256SUMS-v5)。

| 轨道与档位 | 精确体积 | 加权 KL ↓ | BFCL v3 (400) | HumanEval+ (base) | W7900D MTP 速度 (接受率) | 适用硬件 |
| :--- | ---: | ---: | :---: | :---: | :---: | :--- |
| [`v5-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ3_S.gguf?download=true) | 15.59 GiB | `0.03953` | 359 (89.75%) | 87.2% (93.3%) | 121.6 t/s (70.3%) | 8–16 GB 显存 / 紧凑内存 |
| [`v5-Standard-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-IQ4_XS.gguf?download=true) | **17.25 GiB** | `0.02882` | **362 (90.50%)** | 86.6% (92.1%) | 125.2 t/s (72.8%) | 新增瘦身 -1 GiB 档（`llama.cpp`） |
| [`v5-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_M.gguf?download=true) | **18.22 GiB** | `0.02517` | 359 (89.75%) | 87.8% (92.7%) | **131.5 t/s (75.5%)** | **推荐主力 `Q4_K_M`**（`llama.cpp` + Strata） |
| [`v5-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q4_K_L.gguf?download=true) | **20.36 GiB** | `0.01542` | 358 (89.50%) | **88.4% (93.9%)** | 126.9 t/s (73.2%) | 24 GB 显存高精度档 |
| [`v5-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 GiB | **`0.00926`** | 360 (90.00%) | **88.4% (94.5%)** | 124.8 t/s (72.1%) | 32–48 GB 显存（本次测试中最接近 `Q8_0` 参考） |
| [`v5-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ3_S.gguf?download=true) | 15.59 GiB | `0.05348` | 361 (90.25%) | 87.2% (93.9%) | 127.7 t/s (77.0%) | 8–16 GB 显存（无审查） |
| [`v5-Uncensored-Mixed-IQ4_XS.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-IQ4_XS.gguf?download=true) | **17.25 GiB** | `0.04257` | 364 (91.00%) | 87.8% (94.5%) | 128.2 t/s (74.2%) | 新增瘦身 -1 GiB 档（无审查） |
| [`v5-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_M.gguf?download=true) | **18.22 GiB** | `0.03917` | 362 (90.50%) | **88.4% (93.3%)** | **133.4 t/s (74.9%)** | **推荐无审查主力 `Q4_K_M`**（4060 峰值 97 t/s） |
| [`v5-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q4_K_L.gguf?download=true) | **20.36 GiB** | `0.02868` | **366 (91.50%)** | **88.4% (93.9%)** | 131.7 t/s (77.1%) | 24 GB 显存（无审查） |
| [`v5-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v5-Uncensored-Mixed-Q6_K.gguf?download=true) | 26.15 GiB | `0.02342` | **366 (91.50%)** | 87.2% (93.9%) | 130.7 t/s (**79.4%**) | 32–48 GB 显存（无审查） |
| [`mmproj-Qwen4-35B-A3B-v5-BF16.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v5-Mixed-GGUF/resolve/main/mmproj-Qwen4-35B-A3B-v5-BF16.gguf?download=true) | 861 MiB | — | — | — | — | 双轨共用 27 层 ViT 视觉编码器 |

> **Windows / Strata 用户（`Q4_K_M` 或 `Q6_K`）：** 运行 [`scripts/prepare_strata_v5.py`](scripts/prepare_strata_v5.py) 可一键无损拆分并打包（80/81 exact，32 GB 内存 + 8 GB RTX 4060 在 Strata `0.1.79` 下实测 96K 0 读盘、均值 `77.2 t/s`、峰值 `97.0 t/s`）。

## 脱敏原始数据与附件索引

- **完整技术报告：** [`docs/V5.md`](docs/V5.md) · **旧版 v4 报告：** [`docs/V4.md`](docs/V4.md)
- **全 10 档总表与 KL：** [`eval/v5_tier_matrix.json`](eval/v5_tier_matrix.json) · [`eval/kl/v5/kl_summary.json`](eval/kl/v5/kl_summary.json)
- **全部脱敏评测原始数据：** [`eval/lcb/v5/`](eval/lcb/v5/) · [`eval/gpqa/v5/`](eval/gpqa/v5/) · [`eval/allaround/v5/`](eval/allaround/v5/) · [`eval/ifeval/v5/`](eval/ifeval/v5/) · [`eval/bfcl/v5/`](eval/bfcl/v5/) · [`eval/humaneval/v5/`](eval/humaneval/v5/) · [`eval/refusal/v5/`](eval/refusal/v5/) · [`eval/vision/v5/`](eval/vision/v5/) · [`eval/context/v5/`](eval/context/v5/) · [`eval/speed/v5/`](eval/speed/v5/)
- **量化配方、校验码与脚本：** [`recipes/v5/`](recipes/v5/) · [`SHA256SUMS-v5`](SHA256SUMS-v5) · [`scripts/prepare_strata_v5.py`](scripts/prepare_strata_v5.py)

## 开源许可与溯源

全部上游组件均为 **Apache-2.0** 协议。详见 [docs/V5.md](docs/V5.md) 与 [docs/PROVENANCE.md](docs/PROVENANCE.md)。
