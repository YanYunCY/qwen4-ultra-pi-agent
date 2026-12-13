<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

# Qwen4-35B-A3B Pi-Agent v4 / v4.2（BF16 融合 · 分层混合量化 GGUF）

> **最新发布 — v4 Standard 与 v4.2 Uncensored（2026-12-13）：** 全 256 专家 `imatrix` 校准、实测整模型 KL 精选混合精度配方、双轨（`Standard` 原版 + `v4.2-Uncensored` 无审查版），100% 标准 GGUF 原生通吃 `llama.cpp` 与 Strata 零重采样。
> - **v4 Standard Q4K（`18.22 GiB`）：** 加权 KL 仅 **`0.0204`**（比 Unsloth `UD-Q4_K_XL` 小 4.8 GiB 且 KL 更低），BFCL `363/400`，HumanEval+ `147/164`，GPQA-Diamond 补测修正 **`175/198（88.38%）`**（严格 64K 为 `171/198`）。
> - **v4.2 Uncensored Q4K（`18.22 GiB`，强烈推荐）：** `OS-Software Heretic-v3 ×1.00` + `yanauto v2 ×0.45` 正交双路融合——304 道中英有害+成人题（思考关/开）**全遵从率 `98.03%`（仅 `1/304` 硬拒答）**，XSTest 良性误拒全场最低（`5.5% / 16.5%`），**KL `0.0384`**（比 v4.1 降 22%），**BFCL `365/400`**，**HumanEval+ `146/164`**，RTX 4060 8 GB 实测代码 **`82.0–89.5 tok/s`** / 思考 **`86.5–88.2 tok/s`**（`0` 读盘）。
> - **完整 v4 / v4.2 评测报告：** [docs/V4.md](docs/V4.md) · **模型下载：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF)

## v4 / v4.2 模型下载（推荐）

任选下方 **1 份主体 GGUF**（`v4-Standard` 或 `v4.2-Uncensored`）+ **1 份共用上游 PLE 词表**（`PLE-Q4.gguf` 或 `PLE-Q8_0.gguf`）：

| 版本与档位 | 体积 (GiB) | 加权 KL ↓ | 推荐硬件 | SHA-256 |
| :--- | ---: | ---: | :--- | :--- |
| [`v4-Standard-IQ3-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-IQ3-Mixed.gguf?download=true) | 15.43 | `0.0373` | 8–16 GB 显存（32 GB 内存留 `7.8 GB` 空闲） | `9f1f3f0f6519182abc160f0dd041658fa5f40bb8dffab27e7295619d56b82e1d` |
| [`v4-Standard-Q4K-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Q4K-Mixed.gguf?download=true) | 18.22 | **`0.0204`** | 8–12 GB 显存 + 32 GB 内存（RTX 4060 甜点） | `e97d54bd1da0d1535c1e850645700a94e9617c5e87934e0ea0583a502503dbf4` |
| [`v4-Standard-Q4-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Q4-Mixed.gguf?download=true) | 20.58 | **`0.0133`** | 24 GB 显存（全卡常驻） | `6a994a1355ffc732fd2794d3f777dfe72d18105210c2cd4bd70dae5095d0f766` |
| [`v4-Standard-Q6-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4-Standard-Q6-Mixed.gguf?download=true) | 26.15 | **`0.0062`** | 32–48 GB 显存（近 BF16 无损） | `1a71f2da70125ed03282faddd16d201f249bb767f875c765ddd559d932f84b9c` |
| **[`v4.2-Uncensored-IQ3-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-IQ3-Mixed.gguf?download=true)** | 15.43 | `0.0556` | 8–16 GB 显存（留 `7.8 GB` 内存、`0` 读盘） | `5491a8158c2dff792b956055876e31642d26fb5666d476720b6d4b6a95588224` |
| **[`v4.2-Uncensored-Q4K-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Q4K-Mixed.gguf?download=true)** | 18.22 | **`0.0384`** | **主力推荐 8–12 GB + 32 GB 内存**（`82–89.5 t/s`） | `981e30eef145499e33aae0c4d461f1fcf380a71c1b63bd0c192c4071bcb5107f` |
| **[`v4.2-Uncensored-Q4-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Q4-Mixed.gguf?download=true)** | 20.58 | **`0.0305`** | **推荐 24 GB 显存** | `aa76dc4b824152ff5ad53d015918cc55bbd09a0c761628fee590b637d6477850` |
| **[`v4.2-Uncensored-Q6-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v4-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-v4.2-Uncensored-Q6-Mixed.gguf?download=true)** | 26.15 | **`0.0241`** | **推荐 32–48 GB 显存** | `caa1b25b5f23c2e80be7dd700350ec8f0b43cf42ffaa5393f89ae368e5550d51` |

- **校验与配方：** [SHA256SUMS-v4](SHA256SUMS-v4) · [完整 v4 / v4.2 实测与拒答审计](docs/V4.md) · [v4.2 重建配方](recipes/v42/)
- **部署脚本与指南：** [Windows / RTX 4060 Strata 调优指南](docs/WINDOWS.md) · [Linux / ROCm 指南](docs/RUNTIME.md) · [Windows 一键启动脚本 (`scripts/start-qwen4-strata-windows.ps1`)](scripts/start-qwen4-strata-windows.ps1) · [按需自动加载/空闲卸载代理 (`scripts/strata-ondemand-proxy.cjs`)](scripts/strata-ondemand-proxy.cjs)

---

## 历史 v3 归档（已被 v4 / v4.2 替代）

基于官方 [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) 与 [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA` (v3.0)](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA)，采用 **离线 FP32 → BF16 精确融合 + 250-chunk 无泄漏中英/思考均衡 `imatrix` 分层混合量化** 构建的独立 GGUF 权重。

每份独立的 `--no-ple --no-nextn` GGUF **同时原生通吃 `llama.cpp`（`--ple -lzm on`）与 Strata（`qwen4_split_gguf.py` + `iq_pack.py --compat-bf16`）**，路由专家零重采样复用。

> **Hugging Face 下载地址：** [`Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF)  
> **说明：** 早期旧版 `.strata`（基于 S8_K 二次重编码）已下线废弃，全部由本套 BF16 先融后量双引擎 GGUF 替代。

<p align="center">
  <img src="assets/speed-4060-zh.png" alt="RTX 4060 8GB 87.3 tok/s 实测与 Intel 大小核 2.7× 调优" width="100%" />
</p>
<p align="center">
  <img src="assets/benchmarks-zh.png" alt="Qwen4-35B-A3B Pi-Agent v3 四档混合量化全维度实测总表" width="100%" />
</p>

---

## 下载与硬件选型指南

任选下方 **1 份主体 GGUF** + **1 份共用上游 PLE 词表**（`PLE-Q4.gguf` 或 `PLE-Q8_0.gguf`）；可选的 MTP / DFlash2 推测解码草稿头相互独立，所有档位共用。

| 档位文件 | 体积 (GiB) | BPW | 推荐显存 | 最低可用（混合卸载） | SHA-256 |
| :--- | ---: | ---: | :--- | :--- | :--- |
| [`Qwen4-35B-A3B-Pi-Agent-v3-IQ3-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-IQ3-Mixed.gguf?download=true) | 15.17 | 3.72 | **16 GB 显存** *(24 GB 可直开 256K)* | 8 GB 显存 + 24–32 GB 内存 | `ad3da6234ae10ca622fd22dac4835e6a9804ce882e3c9e3f07242c7e87112ee0` |
| [`Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-Q4K-Mixed.gguf?download=true) *(8–12GB 甜点 / 纯线性 K-quant)* | 17.76 | 4.35 | **8–12 GB 显存 + 32 GB 内存** *(CPU MoE 最快，24 GB 直开 256K)* | 8 GB 显存 + 24–32 GB 内存 | `ad2d26d990734729392daebf53f0d7b0d058b0d5d0e041775a45f5a7d647ecee` |
| [`Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-Q4-Mixed.gguf?download=true) *(12–24GB 精度主力)* | 20.08 | 4.92 | **12–24 GB 显存** *(24 GB 全卡常驻)* | 8 GB 显存 + 32 GB 内存 | `7f1416ec6b384fa296f406a21747ae23f84e9a4a3e5c800cb43b763c8d3ee837` |
| [`Qwen4-35B-A3B-Pi-Agent-v3-Q6-Mixed.gguf`](https://huggingface.co/Yanyun233/Qwen4-35B-A3B-Pi-Agent-v3-Mixed-GGUF/resolve/main/Qwen4-35B-A3B-Pi-Agent-v3-Q6-Mixed.gguf?download=true) *(近无损旗舰)* | 26.15 | 6.41 | **32–48 GB 显存** *(256K 仅 31.5 GiB)* | 16–24 GB 显存 + 32–64 GB 内存 | `69dec5eb58d2325209a650680be986c887d8ec8cec22e15efae36ddc775e591c` |

- **共用上游 PLE 词表（二选一）：**
  - [`Qwen4-35B-A3B-PLE-Q4.gguf`（11.52 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q4.gguf?download=true) — SHA-256 `2d98fe1c307fa80497dfc5e10ac47afddee0154a210f420431fe51831cda2c60` *（推荐消费级 PC 使用；实测相对 Q8 PLE 几乎无损：KL 仅增 `+0.0007`，BFCL `91.50%`，HumanEval+ `90.24%`）*
  - [`Qwen4-35B-A3B-PLE-Q8_0.gguf`（21.76 GB）](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/be0314cb8e869650794a139c336a62af475ec561/Qwen4-35B-A3B-PLE-Q8_0.gguf?download=true) — SHA-256 `d40e5a44c5859d1a9c215c219feb1108d212898f8f3b74565703e3147d7bbf56` *（推荐 48 GB+ 工作站使用）*
- **校验与配方：** [SHA256SUMS](SHA256SUMS) · [溯源与 BF16 融合审计](docs/PROVENANCE.md) · [量化配方目录](recipes/)
- **部署教程：** [Linux / ROCm 与大显存部署指南](docs/RUNTIME.md) · [Windows / NVIDIA 消费级显卡部署指南](docs/WINDOWS.md) · [Windows Strata 一键启动脚本 (`scripts/start-qwen4-strata-windows.ps1`)](scripts/start-qwen4-strata-windows.ps1)

---

## 架构感知分层量化设计

1. **精确离线 FP32 → BF16 融合（`310/310` 张量审计一致）：** 与原作者 `bf16_merge_audit_v30.json` 数值完全对齐（`40` 个全注意力 + `150` 个 Gated-DeltaNet + `120` 个 Shared-Expert MLP；`mean_rel_dW_fp32 = 0.010028`，`bf16_pct_changed_mean = 78.92%`，详见 [`recipes/merge_audit.json`](recipes/merge_audit.json)）。
2. **分层精度保护策略：**
   - **80 个控制流张量：** 全系保 **`BF16`**（Hyper-Connections、QSA Indexer、DeltaNet `ssm_beta_alpha`、PLE value/conv1d）。
   - **310 个 Pi-Agent v3 微调核心张量：** `Q6-Mixed` / `Q4-Mixed` / `Q4K-Mixed` 全保 **`Q8_0`**，`IQ3-Mixed` 保 **`Q6_K`**。
   - **边缘敏感 MoE 层（首尾 6–8 层）：** 单独提档保护（`Q8_0/Q6_K`、`Q5_K`、`Q5_K/Q4_K` 或 `IQ4_NL/XS`）。
   - **无泄漏 250-chunk 中英/思考均衡 `imatrix`：** 650 条均衡中文/英文及 `<think>` 思考校准样本，与 KL 评测集 **0% 重叠**。
3. **双引擎零重采样兼容：** 经 Strata `0.2.29`（`qwen4_split_gguf.py` + `iq_pack.py --compat-bf16`）实测，全部 10,240 个路由专家、310 个 Pi 核心权重及 80/81 个控制流张量均 **0 重采样、0 误差**，仅 1 个极小卷积核 `blk.1.ple_conv1d.weight` 做 `BF16 → F16` 舍入（最大误差 `2.98e-08`）。

---

## 权威质量验收结果

### 1. 四象限全词表 KL 散度（对比精确 `BF16+Pi + PLE-Q8_0` 参考）

工具：`llama-perplexity --kl-divergence`（`-c 512 -b 512 -ub 512`），覆盖 4 个独立无泄漏切片（`zh_plain` / `zh_think` / `en_plain` / `en_think`）：

| 档位（PLE） | `zh_plain` KLD | `zh_think` KLD | `en_plain` KLD | `en_think` KLD | Top-1 匹配率 | 中/英比 (普通 / 思考) |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| **`Q6-Mixed` (PLE-Q8)** | **0.00418** | **0.00499** | **0.00284** | **0.00322** | **95.69% – 99.22%** | 1.47× / 1.55× |
| **`Q4-Mixed` (PLE-Q8)** | **0.00973** | **0.01177** | **0.00746** | **0.00788** | **93.47% – 98.43%** | 1.31× / 1.49× |
| **`Q4-Mixed` (PLE-Q4)** | **0.01041** | **0.01262** | **0.00825** | **0.01158** | **93.24% – 98.43%** | 1.26× / 1.09× |
| **`Q4K-Mixed` (PLE-Q8)** | **0.01776** | **0.02155** | **0.01219** | **0.01222** | **92.02% – 98.61%** | 1.46× / 1.76× |
| **`Q4K-Mixed` (PLE-Q4)** | **0.01806** | **0.02168** | **0.01532** | **0.01409** | **91.88% – 98.30%** | 1.18× / 1.54× |
| **`IQ3-Mixed` (PLE-Q8)** | **0.02731** | **0.03241** | **0.02012** | **0.02156** | **90.57% – 98.04%** | 1.36× / 1.50× |

*横向参照：* 上游原作者实测 `Stock UD-IQ4_XS vs Q8_0` 的 WikiText-2 KL 噪声为 `0.0642`，`v3.0 UD-IQ4_XS vs Q8_0` 为 `0.0288`。本套全系 4 档的思考/非思考比值均稳定在 `1.00×–1.21×`，无思考异常放大。

### 2. BFCL v3（400 题）与 HumanEval / HumanEval+（164 题）

测试环境：`llama.cpp`、8K、`temp=0`、`seed=31415`、`reasoning_effort="none"`、0 错误、0 长度截断；HumanEval+ 采用 EvalPlus v0.1.10 隔离 WASI 沙盒评分（含 30 秒超时复测）：

| 模型版本 | 主体体积 | BFCL `parallel` (200) | BFCL `parallel_multiple` (200) | **BFCL 合计 (400)** | **HumanEval (base)** | **HumanEval+ (plus)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 官方原版 Stock `UD-IQ4_XS` *(上游基线)* | — | 64.50% (129) | 77.00% (154) | **70.75% (283)** | — | 87.80% (144) |
| 作者官方 `v3.0 UD-IQ4_XS` *(上游对标)* | — | 93.00% (186) | 89.50% (179) | **91.25% (365)** | — | 88.41% (145) |
| **`Q6-Mixed` (PLE-Q8)** | 26.15 GiB | 93.00% (186) | 89.00% (178) | **91.00% (364)** | 92.68% (152) | **88.41% (145)** |
| **`Q4-Mixed` (PLE-Q8)** | 20.08 GiB | 93.50% (187) | **90.50% (181)** | **92.00% (368)** | 93.29% (153) | **88.41% (145)** |
| **`Q4-Mixed` (PLE-Q4)** | 20.08 GiB | 93.00% (186) | 90.00% (180) | **91.50% (366)** | **94.51% (155)** | **90.24% (148)** |
| **`Q4K-Mixed` (PLE-Q4)** | 17.76 GiB | **95.00% (190)** | 88.00% (176) | **91.50% (366)** | 93.29% (153) | **89.02% (146)** |
| **`IQ3-Mixed` (PLE-Q8)** | 15.17 GiB | 92.50% (185) | 90.00% (180) | **91.25% (365)** | 92.68% (152) | **89.02% (146)** |

### 3. 长上下文三针大海捞针召回（64K / 256K）与深度思考（`high` / `xhigh`）

在 AMD Radeon PRO W7900D 48 GiB（`llama-server`, `-fa on -ctk q8_0 -ctv q8_0 -lzm on`，无 MTP 裸跑）实测：

| 档位 | 上下文 | 实际 Prompt Tokens | Prefill tok/s | Decode tok/s | 峰值显存 | 3 针顺序精确召回 |
| :--- | :---: | ---: | ---: | ---: | ---: | :---: |
| **`IQ3-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,812.3 / 858.3 | 56.6 / 34.7 | **17.1 / 20.4 GiB** | **3/3 & 3/3 精确命中** |
| **`Q4K-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,811.7 / 857.8 | 55.8 / 34.4 | **19.7 / 23.0 GiB** | **3/3 & 3/3 精确命中** |
| **`Q4-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,971.7 / 889.5 | 53.1 / 33.1 | **22.0 / 25.3 GiB** | **3/3 & 3/3 精确命中** |
| **`Q6-Mixed`** | **64K / 256K** | 59,241 / 240,041 | 1,905.4 / 876.1 | 53.8 / 33.5 | **28.1 / 31.5 GiB** | **3/3 & 3/3 精确命中** |

全部档位均通过 `reasoning_effort="high"` 与 `"xhigh"` 多步逻辑与数论证明实测，思考链清晰无复读。

### 4. 完整 GPQA-Diamond 科学推理实测（198 题，`xhigh`，本机 RTX 4060 8GB）

在本机 **NVIDIA RTX 4060 Laptop 8 GiB + 32 GiB 内存**（Windows 11）上绕过 Pi Agent 直连模型接口实测 `zero-shot pass@1`（Strata `0.1.77` + DFlash2，`Q4K-Mixed` + `PLE-Q4`，`96K` 上下文，官方 Qwen4 采样：`reasoning_effort=xhigh`, `temp=1.0`, `top_p=0.95`, `top_k=20`, `min_p=0`, `pp=0`, `rp=1.0`, `seed=42`；完整无污染逐题元数据见 [eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.md) 与 [JSON](eval/gpqa/diamond-198-xhigh-q4k-mixed-2026-12-10.json)）：

| 维度 / 学科 | 全量成绩（198 题） | 正常思考完成 *（未撞 48K 护栏）* | 撞 Strata 48K 护栏 | 吞吐与稳定性 |
| :--- | :---: | :---: | :---: | :--- |
| **GPQA-Diamond 合计** | **`84.34%` (167/198)** | **`87.57%` (162/185)** | `38.5%` (5/13) | 均速 **`82.8 tok/s`**（单题峰值 `115.9`）· `5.39 h` 生成 `152.5 万` tokens · `0` 报错 |
| **Physics（物理）** | **`95.3%` (82/86)** | **`95.3%` (81/85)** | `1/1` | 较旧版 v0.1.0（`90.7%`, 78/86）显著提升 |
| **Chemistry（化学）** | `80.6%` (75/93) | **`85.5%` (71/83)** | `4/10` | 10 道超长有机合成题触发 48K 思考上限强制收卷 |
| **Biology（生物）** | `52.6%` (10/19) | `58.8%` (10/17) | `0/2` | 已知偏科短板（`Pi-Agent-LoRA v3.0` + 偏重代码的 `imatrix` + `PLE-Q4`） |

*客观对照说明（参考原版 Stock BF16：HF 社区 `86.9%` / ISTA-DASLab 满上下文三轮均值 `88.72%`）：* 扣除 Strata 96K 上下文内置 `49,152`（48K）思考强收卷的 13 题后，正常完成题准确率达 **`87.57%`**（距无 LoRA 原版 BF16 仅 `-1.15%`），物理逻辑推理 **`95.3%`** 几乎零损；裸分 `84.34%` 的主要扣分项来自 48K 强收卷（贡献 8 错）以及生物百科短板（`52.6%`），将在下一代 **v4** 全 256 专家均衡校准版中重点补平。

---

## 实测吞吐汇总（云端 48GB 与本机 RTX 4060 8GB）

### AMD Radeon PRO W7900D 48 GiB（Linux ROCm）

| 引擎与加速模式 | 档位（上下文） | 中文问答 | Python 代码 | 深度思考 (`high`) | 峰值显存 |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **Strata Linux `0.1.76` + DFlash2** | `IQ3-Mixed` (8K) | 98.9 tok/s | **174.9 tok/s** | **122.8 tok/s** | 18.0 GiB |
| **Strata Linux `0.1.76` + DFlash2** | `Q4-Mixed` (8K / 64K) | **105.1 / 106.1 tok/s** | **161.5 / 163.8 tok/s** | **115.5 / 116.8 tok/s** | 24.5 / 25.3 GiB |
| **Strata Linux `0.1.76` + DFlash2** | `Q6-Mixed` (8K) | **109.2 tok/s** | **156.8 tok/s** | 116.4 tok/s | 30.1 GiB |
| **Strata Linux `0.1.76` + MTP** | `Q4-Mixed` / `Q6-Mixed` (8K) | 104.5 / 106.8 tok/s | 156.6 / 151.3 tok/s | **121.8 / 123.6 tok/s** | 24.5 / 30.1 GiB |
| **`llama-server` + MTP (`Q8_0`)** | `IQ3` / `Q4` / `Q6` (8K) | 90.7 / 85.4 / 89.7 tok/s | 128.5 / 126.8 / 122.5 tok/s | 110.8 / 111.2 / 106.6 tok/s | 17.9 / 22.9 / 29.0 GiB |
| `llama-server`（裸跑，无 MTP） | `IQ3` / `Q4` / `Q6` (8K) | 71.5 / 65.4 / 66.7 tok/s | 71.3 / 65.6 / 66.6 tok/s | 71.2 / 65.4 / 66.4 tok/s | 16.1 / 21.1 / 27.2 GiB |

### NVIDIA RTX 4060 Laptop 8 GiB + 32 GiB 内存（Windows，`PLE-Q4`）

> **🔥 重要调优发现（Intel 大小核 + 8 GB 显卡 + 32 GB 内存提速 2.7×）：** 在 Intel 混合架构 CPU（P+E 大小核）上，Strata 默认 15 线程会把慢速 E-core 小核混入每层同步屏障，拖慢超 2.6 倍；同时 Windows 32 GB 内存下默认 4 GiB 余量易触发约 14.3 GiB 的单进程 `cudaHostAlloc` 锁定内存上限（`[pinned-memory-exhausted]`）。只需加上 **`--pool-affinity p-cores`**（软件绑核即可，无需去 BIOS 关小核；**AMD 标准全大核 CPU 如 Ryzen Zen 3/4/5 无小核屏障问题，保持默认 `--pool-affinity all` 即可**）并设置 **`$env:STRATA_RESIDENT_HEADROOM_GIB = '5.5'`**，即可在安全余量内把 `Q4K-Mixed` 全部 10,240 个专家 100% 锁进显存+内存（**0 专家文件回退读盘**），实测速度从 `21–33 tok/s` 暴涨至 **`57.7–87.3 tok/s`**、TTFT 压到 **`0.38–0.84 s`**！完整原理与一键命令见 [docs/WINDOWS.md](docs/WINDOWS.md)。

| 档位与引擎配置 | 上下文 | 中文问答 | Python 代码 | 深度思考 (`high`) | 并行工具调用 | 峰值显存 | 单次读盘 |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`Q4K-Mixed` · Strata `0.1.77` + DFlash2** (`--pool-affinity p-cores`, `HEADROOM=5.5G`, `--ple-io direct`) | 8K | **57.7 tok/s** *(TTFT 0.38s)* | **87.3 tok/s** *(TTFT 0.61s)* | **72.9 tok/s** *(TTFT 0.67s)* | **58.7 tok/s** *(PP 289)* | **7.09 GiB** | **0 专家读盘** *(7–13 MiB PLE)* |
| **`Q4K-Mixed` · Strata `0.1.77` + DFlash2** (`p-cores`, `--prompt-cache 1`, `HEADROOM=5.5G`) | **96K ★ / 128K** | **50.4 tok/s** *(64K)* | **73.9 / 67.8 tok/s** *(96K/128K)* | **74.7–79.1 tok/s** *(49K 实测)* | **42.1 tok/s** *(64K)* | **6.73 / 6.84 GiB** | `14.4 GiB` WS *(系统余 5.2 GiB)* |
| `Q4K-Mixed` · Strata `0.1.77` + DFlash2 *（默认 15 核混跑）* | 8K | 21.2 tok/s | 32.6 tok/s | 27.8 tok/s | 20.6 tok/s | 6.88 GiB | 7.7–13.1 MiB *(8K 读盘计划 0 GB)* |
| **`Q4K-Mixed` · Strata `0.1.77` + MTP** (`--ple-io direct`) | 8K | 17.5 tok/s | 20.7 tok/s | 17.2 tok/s | **25.4 tok/s** | **6.90 GiB** | 7.4–11.4 MiB *(8K 读盘计划 0 GB)* |
| **`Q4K-Mixed` · `llama-server.exe b12973` + MTP** (`--n-cpu-moe 39 -t 8`) | 64K | **23.3 tok/s** | **29.3–34.3 tok/s** | **30.7 tok/s** | — | **6.70 GiB** | 0 (mmap) |
| `Q4-Mixed` · Strata `0.1.77` + DFlash2 (`--ple-io direct`) | 8K | 14.8 tok/s | 30.3 tok/s | **29.0 tok/s** | 23.1 tok/s | 7.19 GiB | 7.7–13.6 MiB |
| `Q4-Mixed` · Strata `0.1.77` + MTP (`--ple-io direct`) | 8K / 32K / 64K | 18.0 tok/s | 27.9 / 29.1 / **44.7 tok/s** | 21.4 tok/s | 24.8 tok/s | 7.12–7.26 GiB | 8.2–11.6 MiB |
| `Q4-Mixed` · `llama-server.exe b12973` + MTP (`--n-cpu-moe 39 -t 8`) | 64K | 18.0 tok/s | 22.3–32.6 tok/s | 24.8 tok/s | — | 6.65–6.71 GiB | 0 (mmap) |

---

## 来源致谢与许可协议

- **官方基座模型：** [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Apache 2.0）
- **Pi-Agent 适配器：** [`jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA`](https://huggingface.co/jamesarslan/Qwen4-35B-A3B-Pi-Agent-LoRA) v3.0（Apache 2.0）
- **开源协议：** Apache 2.0（详见 [LICENSE](LICENSE)、[NOTICE](NOTICE)）
