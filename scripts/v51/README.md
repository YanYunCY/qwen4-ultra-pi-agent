# Pi-Agent v5.1 Windows CUDA

[Setup, files and rollback](../../docs/DEPLOY-V51.md) · [中文部署说明](../../docs/DEPLOY-V51.md#中文快速开始) · [F16 patch and build](../../docs/STRATA-V51.md)

Keep `pi.py`, `weights.py`, `probe.py` and `start.ps1` together. Use the patched Strata v0.2.48 CUDA engine, control 0.1.100, an original v5.1 main GGUF, external PLE and BF16 projector. Run the following commands from this directory after preparing the files in the guide.

```powershell
$root = 'D:\pi-kit'
.\start.ps1 doctor --root $root
.\start.ps1 prepare --root $root
.\start.ps1 test --root $root
.\start.ps1 serve --root $root
```

按上方说明准备原件、独立 PLE、视觉组件和补丁引擎，保留整个脚本目录。`doctor` 做预检，`prepare` 构建新副本，`test` 实测推理。前一步失败时请先排查。`serve` 在本机启动服务，按 Ctrl+C 退出。运行 `python -B test_kit.py` 可进行离线回归检查。
