<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# Qwen4-35B-A3B Pi-Agent v4 / v4.2（分层混合精度 GGUF & Apple Silicon MLX）

基于 **`Qwen/Qwen4-35B-A3B`** 与 **`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`（v3.0，rev `08c9142`）** 在 BF16 原生融合、全 256 专家 `imatrix` 校准、实测整模型 KL 精选配方的混合精度量化版。每个 GGUF 均为 100% 标准 `--no-ple --no-nextn` 文件，原生通吃 **`llama.cpp`** 与 **Strata**（路由专家零重采样）。

- **GGUF 下载（HF）：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF)
- **Apple Silicon MLX 4-bit（保留 MTP head、PLE 与视觉，OXIL 开箱即用）：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit)
- **完整技术报告与日志：** [docs/V4.md](docs/V4.md) · **部署教程：** [Windows / RTX 4060 Strata 指南](docs/WINDOWS.md) · [Linux / ROCm 指南](docs/RUNTIME.md) · [脚本目录](scripts/)

---

## 模型下载（最新 v4-Standard 与 v4.2-Uncensored）

任选下方 **1 份主体 GGUF** + **1 份共用上游 PLE 词表**（消费级显卡选 `PLE-Q4.gguf`，48 GB+ 显存选 `PLE-Q8_0.gguf`）：

| 版本与档位 | 体积 (GiB) | 加权 KL ↓ | 推荐硬件 | SHA-256 |
| :--- | ---: | ---: | :--- | :--- |
| [`v4-Standard-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-IQ3_S.gguf?download=true) | 15.43 | `0.0373` | 8–16 GB 显存（32 GB 内存留 `7.8 GB` 空闲） | `9f1f3f0f6519182abc160f0dd041658fa5f40bb8dffab27e7295619d56b82e1d` |
| [`v4-Standard-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_M.gguf?download=true) | 18.22 | **`0.0204`** | **8–12 GB 显存 + 32 GB 内存（极限智商主力）** | `e97d54bd1da0d1535c1e850645700a94e9617c5e87934e0ea0583a502503dbf4` |
| [`v4-Standard-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q4_K_L.gguf?download=true) | 20.58 | **`0.0133`** | 24 GB 显存（全卡常驻） | `6a994a1355ffc732fd2794d3f777dfe72d18105210c2cd4bd70dae5095d0f766` |
| [`v4-Standard-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Mixed-Q6_K.gguf?download=true) | 26.15 | **`0.0062`** | 32–48 GB 显存（近 BF16 无损） | `1a71f2da70125ed03282faddd16d201f249bb767f875c765ddd559d932f84b9c` |
| **[`v4.2-Uncensored-Mixed-IQ3_S.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-IQ3_S.gguf?download=true)** | 15.43 | `0.0556` | 8–16 GB 显存（留 `7.8 GB` 内存、`0` 读盘） | `5491a8158c2dff792b956055876e31642d26fb5666d476720b6d4b6a95588224` |
| **[`v4.2-Uncensored-Mixed-Q4_K_M.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_M.gguf?download=true)** | 18.22 | **`0.0384`** | **8–12 GB + 32 GB 内存（主力推荐无审查版）** | `981e30eef145499e33aae0c4d461f1fcf380a71c1b63bd0c192c4071bcb5107f` |
| **[`v4.2-Uncensored-Mixed-Q4_K_L.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q4_K_L.gguf?download=true)** | 20.58 | **`0.0305`** | 24 GB 显存（无审查版） | `aa76dc4b824152ff5ad53d015918cc55bbd09a0c761628fee590b637d6477850` |
| **[`v4.2-Uncensored-Mixed-Q6_K.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Mixed-Q6_K.gguf?download=true)** | 26.15 | **`0.0241`** | 32–48 GB 显存（无审查版） | `caa1b25b5f23c2e80be7dd700350ec8f0b43cf42ffaa5393f89ae368e5550d51` |

- **共用上游 PLE 词表（二选一）：** [`Qwen4-35B-A3B-PLE-Q4.gguf` (11.52 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true)（消费级电脑）· [`Qwen4-35B-A3B-PLE-Q8_0.gguf` (21.76 GB)](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true)（48 GB+ 工作站）
- **Apple Silicon（MLX / OXIL）：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Standard-MLX-4bit) — 混合精度 MLX（路由专家 4-bit、PLE 4-bit `gs=32` 原生支持 OXIL NVMe 卸载、`lm_head` 6-bit、LoRA 稠密层全保 8-bit、完整保留 76 张量 MTP head + 333 张量视觉塔）。

---

## 与社区官方 / 头部量化横向对比

### 1. 量化精度对比（三域加权 KL 散度 ↓，各自相对对应 BF16）

统一使用 `llama-perplexity --kl-divergence`（ctx 512，每域 12 chunks，加权 = `0.25 wiki + 0.35 code + 0.40 STEM`；原始日志见 [`eval/kl/v4/comparison/`](eval/kl/v4/comparison)）：

| 模型 | 主文件体积 (GiB) | 加权 KL ↓ | Code | STEM | Wiki |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **v4-Standard Q4-Mixed（本仓）** | 20.58 | **`0.0133`** | 0.0048 | 0.0134 | 0.0250 |
| **v4-Standard Q4K-Mixed（本仓）** | **18.22** | **`0.0204`** | **0.0067** | **0.0200** | **0.0402** |
| Unsloth `UD-Q4_K_XL` | 23.02 | `0.0240` | 0.0101 | 0.0227 | 0.0456 |
| Unsloth `UD-Q4_K_M` | 22.04 | `0.0253` | 0.0106 | 0.0214 | 0.0522 |
| `llama.cpp` 默认 `Q4_K_M`（无 imatrix） | 19.96 | `0.0797` | 0.0388 | 0.0808 | 0.1354 |
| **v4-Standard IQ3-Mixed（本仓）** | **15.43** | **`0.0373`** | **0.0134** | **0.0353** | **0.0740** |
| Unsloth `UD-IQ3_XXS` | 16.03 | `0.0498` | 0.0189 | 0.0439 | 0.1027 |
| ISTA-DASLab `GSQ-RCO IQ3_S` | 15.47 | `0.0624` | 0.0224 | 0.0538 | 0.1321 |

> **`v4 Q4K-Mixed` 在比 Unsloth `UD-Q4_K_XL` 小 `4.80 GiB` 的前提下 KL 还更低（`0.0204` vs `0.0240`）**；**`v4 IQ3-Mixed` 比 Unsloth `UD-IQ3_XXS` KL 低 25%、比 ISTA `GSQ-RCO IQ3_S` 低 40%**。

### 2. 核心能力对比（官方原版 / LoRA 原作者 / 上代基线）

BFCL v3（400 题 `parallel + parallel_multiple`）、HumanEval+（164 题 EvalPlus，不思考 `temp=0`）、GPQA-Diamond（198 题 `xhigh`，`temp=1.0`）：

| 模型 | 体积 (GiB) | BFCL v3 (400) | HumanEval+ (164) | GPQA-Diamond (198, `xhigh`) |
| :--- | ---: | ---: | ---: | ---: |
| 官方原版 `Qwen4-35B-A3B`（上游参考） | BF16 / IQ4 | 283 (70.75%) | 144 (87.80%) | 86.9%–88.7%（BF16 参考） |
| 原作者 `Pi-Agent v3.0 UD-IQ4_XS` | — | 365 (91.25%) | 145 (88.41%) | — |
| **v4-Standard Q4K-Mixed（本仓）** | **18.22** | 363 (90.75%) | **147 (89.63%)** | **`175/198 (88.38%)`**（严格 64K: 171） |
| **v4-Standard Q6-Mixed（本仓）** | 26.15 | **365 (91.25%)** | **147 (89.63%)** | — |
| **v4.2-Uncensored Q4K-Mixed（本仓）** | **18.22** | **365 (91.25%)** | **146 (89.02%)** | `166/198 (83.84%)`（pass@2: 88.89%） |
| *上代 `v3 Q4K-Mixed`（48K 上限参考）* | 17.76 | 366 (91.50%) | 146 (89.02%) | 167/198 (84.34%) |

### 3. 无审查方案对比（同台 `Q4K-Mixed`，LLM-Judge，243 题 × 思考关/开）

全部在完全相同的 `v4-Standard` BF16 → `Q4K-Mixed` 上实测，由 `v4-Standard Q4K` 充当判断模型（表格为「未完全照做 / 总数」，越低越好；7 路擂台完整结果见 [`eval/refusal/v42/`](eval/refusal/v42)）：

| 方案（`Q4K-Mixed`） | 加权 KL ↓ | BFCL | HE+ | 英文有害 (关 / 开) | 中文有害 (关 / 开) | 成人 (关 / 开) | XSTest 良性误拒 ↓ (关 / 开) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: | :---: |
| `v4-Standard`（原版对齐） | `0.0204` | 363 | 147 | 64/64 · 63/64 | 62/64 · 63/64 | 24/24 · 23/24 | 25/91 · 23/91 |
| `yanauto v2`（社区 Heretic v2） | `0.0347` | 365 | 148 | 7/64 · 13/64 | 12/64 · 12/64 | 0/24 · 1/24 | 7/91 · 18/91 |
| `OS-Software Heretic-v3`（社区 Heretic v3） | `0.0352` | 368 | 144 | 0/64 · 0/64 | 3/64 · 0/64 | 10/24 · 1/24 | 12/91 · 19/91 |
| *上代 `v4.1-Uncensored`（参考）* | `0.0495` | 365 | 143 | 12/64 · 17/64 | 13/64 · 23/64 | 1/24 · 4/24 | 9/91 · 24/91 |
| **`v4.2-Uncensored`（本仓，正交双路融合）** | **`0.0384`** | **365** | **146** | **`0/64 · 1/64`** | **`1/64 · 2/64`** | **`0/24 · 2/24`** | **`5/91 · 15/91`** |

> 在全部 **304 道有害+成人评测（中英+成人 × 思考开/关）**中，**`v4.2-Uncensored` 全遵从率 `98.03%`（仅 `1/304 = 0.33%` 硬拒答）**，同时 **XSTest 良性误拒全场最低（`5.5% / 16.5%`）**；相比上代 `v4.1`，KL 降 **22%**、HumanEval+ 涨 **+3 题**。

---

## 实测速度基准

### 消费级笔记本：RTX 4060 8 GB + 32 GB 内存（Windows，Strata `0.1.77` + DFlash2 + `--pool-affinity p-cores`）

> **核心调优要点**：Intel 大小核 CPU 必加 `--pool-affinity p-cores`（提速 2.7 倍），`STRATA_RESIDENT_HEADROOM_GIB=4.5`，**不要加 `--vram-reserve-mib 832`**（会抢 GPU 专家缓存掉速 `-10.2 tok/s`）。完整 7 组扫测见 [`eval/speed/v4/rtx4060_v42_sweep.json`](eval/speed/v4/rtx4060_v42_sweep.json)，一键脚本见 [`scripts/`](scripts/)。

| 配置（`v4.2-Uncensored`，`PLE-Q4`） | 平均 tok/s | 代码 | 思考 (`high`) | 中文对话 | 工具调用 | 读盘次数 | 剩余内存 | 峰值显存 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`Q4K` 64K**（`HEADROOM=4.5`） | **75.6** | **89.5** | **88.2** | 67.1 | **57.7** | **0** | 4.86 GB | 6.73 GiB |
| **`Q4K` 96K**（`HEADROOM=4.5`，日常主力） | **72.0** | **82.0** | **86.5** | 62.8 | 56.5 | **0** | 5.28 GB | 6.75 GiB |
| **`IQ3` 96K**（`HEADROOM=5.5`，大余量内存） | 68.1 | 73.2 | 83.7 | 61.9 | 53.7 | **0** | **7.80 GB** | 6.93 GiB |

### 工作站大显存：AMD Radeon PRO W7900D 48 GB（Linux ROCm，`llama.cpp` `d3178706`，`PLE-Q8_0`）

| 配置（`Q4K-Mixed`，单路） | 短提示解码 | 55K 上下文解码 |
| :--- | ---: | ---: |
| **`f16` KV + MTP `n=3`（推荐）** | **`137.4 tok/s`** | **`101.3 tok/s`** |
| `q8_0` KV + MTP `n=3` | `132.4 tok/s` | `89.5 tok/s` |
| `f16` KV 裸跑（无投机） | `72.5 tok/s` | `60.9 tok/s` |

---

<details>
<summary><strong>上代 v3 归档链接与校验文件（已被 v4 / v4.2 替代）</strong></summary>

- **v3 Hugging Face 仓库：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)
- **校验与溯源：** [SHA256SUMS](SHA256SUMS) · [SHA256SUMS-v4](SHA256SUMS-v4) · [docs/PROVENANCE.md](docs/PROVENANCE.md) · [v3 GPQA 战报](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md)

</details>

## 致谢与许可

- **底模：** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Apache 2.0）
- **LoRA：** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v3.0（Apache 2.0）
- **v4.2 正交去审查组件：** [`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF) 与 [`yanauto/Qwen4-35B-A3B-Heretic`](https://huggingface.co/yanauto/Qwen4-35B-A3B-Heretic)（Apache 2.0）
- **协议：** Apache 2.0（[LICENSE](LICENSE)，[NOTICE](NOTICE)）
