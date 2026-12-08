# Windows / NVIDIA smoke test

Use a current [official Windows Strata release](https://github.com/Niko1221/Strata/releases) with native Qwen4 support. Use the same merged Ultra model as this repository; do not rename it over Strata's stock model. Verify the downloaded file with `Get-FileHash -Algorithm SHA256` against [SHA256SUMS](../SHA256SUMS).

On an 8 GiB RTX 4060, start with the smaller Q4 PLE sidecar, 8K context, one slot, no draft model, no vision and no Loop. This configuration loaded and answered short requests on an 8 GiB RTX 4060 Laptop GPU with 32 GB RAM, but sustained disk offload made it a poor daily-use match on that machine. Strata's planner may need to spill weights to RAM or NVMe; check the plan and available disk before launching. Q4 PLE is **not** the Q8 PLE used for the Radeon benchmarks, so accuracy/performance may differ. Windows uses the native launcher, not this repository's Bash/HIP profile generator.

With a custom `--model-path`, the tested Strata 0.2.29 build did not automatically fetch the PLE or tokenizer. Follow [Downloads and PLE profiles](../README.md#downloads-and-ple-profiles) to put Q4 PLE and `tokenizer/` next to the model.

In PowerShell, change the file path to your actual download. Preview what Strata will start:

```powershell
$model = "D:\Models\Qwen4-35B-A3B-Ultra-Pi-Agent-v3.strata"
Get-FileHash -Algorithm SHA256 $model
$opts = @('--family','qwen4-35b-a3b','--model-path',$model,'--backend','nvidia',
          '--context','8192','--parallel','1','--ple','q4','--mtp','off',
          '--drafting','off','--vision','off','--loop','off','--access','local',
          '--port','8081','--no-tui')
strata launch @opts --plan
```

If the plan shows the intended custom model, a supported NVIDIA backend, and storage you can spare, run `strata launch @opts`. When it prints the loopback URL, check the chat UI or `Invoke-RestMethod http://127.0.0.1:8081/v1/models`. Start with a short prompt; do not compare to the 48 GiB Radeon results until you have measured the local run. The RTX 4060 smoke test verified both ordinary and thinking responses, not long-context or leaderboard performance. The short chat and code requests decoded at 4.86 and 5.53 tokens/s, respectively; dedicated VRAM peaked at 7,691 MiB. This is not a comparison to the Radeon setup.
