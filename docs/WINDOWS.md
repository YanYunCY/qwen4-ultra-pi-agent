# Windows / NVIDIA smoke test (not benchmarked)

Use a current [official Windows Strata release](https://github.com/Niko1221/Strata/releases) with native Qwen4 support. Use the same merged Ultra model as this repository; do not rename it over Strata's stock model. Verify the downloaded file with `Get-FileHash -Algorithm SHA256` against [SHA256SUMS](../SHA256SUMS).

On an 8 GiB RTX 4060, start with the smaller Q4 PLE sidecar, 8K context, one slot, no draft model, no vision and no Loop. These are first-launch settings, not a claim that the merged model was tested on an 8 GiB card. Strata's planner may need to spill weights to RAM or NVMe; check the plan and available disk before launching. Q4 PLE is **not** the Q8 PLE used for the Radeon benchmarks, so accuracy/performance may differ. Windows uses the native launcher, not this repository's Bash/HIP profile generator.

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

If the plan shows the intended custom model, a supported NVIDIA backend, and storage you can spare, run `strata launch @opts`. When it prints the loopback URL, check the chat UI or `Invoke-RestMethod http://127.0.0.1:8081/v1/models`. Start with a short prompt; do not compare to the 48 GiB Radeon results until you have measured the local run. Compatibility, memory pressure, and speed on this Windows machine remain unverified.
