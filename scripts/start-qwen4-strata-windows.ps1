<#
.SYNOPSIS
    Launch Qwen4-35B-A3B Pi-Agent v4 / v4.2 (Q4K-Mixed / Q4-Mixed / IQ3-Mixed) on Windows with Strata + DFlash2/MTP
    and the 2.7x Intel Hybrid CPU + 8GB VRAM tuning (--pool-affinity p-cores, STRATA_RESIDENT_HEADROOM_GIB=4.5, no --vram-reserve-mib).

.EXAMPLE
    # Recommended v4.2 96K sweet spot (82.0 tok/s code / 86.5 tok/s thinking, 6.9 GiB VRAM, 5.3 GiB free RAM, 0 disk reads on 32GB):
    .\start-qwen4-strata-windows.ps1 -PackDir "D:\Models\v42-q4k-unc-strata" -PleGguf "D:\Models\Qwen4-35B-A3B-PLE-Q4.gguf"

    # Maximum 64K fastest mode (89.5 tok/s code / 88.2 tok/s thinking, 0 disk reads):
    .\start-qwen4-strata-windows.ps1 -PackDir "D:\Models\v42-q4k-unc-strata" -PleGguf "D:\Models\Qwen4-35B-A3B-PLE-Q4.gguf" -Context 65536
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$PackDir,
    [Parameter(Mandatory = $true)]
    [string]$PleGguf,
    [string]$MtpDir = '',
    [string]$Dflash2Pack = '',
    [int]$Port = 8081,
    [ValidateSet(8192, 16384, 32768, 65536, 98304, 131072)]
    [int]$Context = 98304,
    [ValidateSet('dflash2', 'mtp', 'none')]
    [string]$Drafting = 'dflash2',
    [string]$PoolAffinity = 'p-cores',
    [string]$HeadroomGiB = '4.5',
    [int]$PromptCache = 1,
    [int]$PromptCacheEvery = 0,
    [int]$ConversationCacheMiB = 0,
    [string]$ModelName = 'qwen4-35b-a3b-pi-agent-v4.2-Uncensored-Q4K-Mixed'
)

$ErrorActionPreference = 'Stop'
$env:STRATA_RESIDENT_HEADROOM_GIB = $HeadroomGiB

$strata = Join-Path $env:LOCALAPPDATA 'Strata\terminal\current\bin\strata.cmd'
$engine = Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Strata\components\shapes\q4_lite\engine') -Filter 'strata.exe' -Recurse -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
$ranks  = Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Strata\terminal') -Filter 'qwen4_strp_ranks.bin' -Recurse -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName

$pack  = Join-Path $PackDir 'pack'
$trunk = Join-Path $PackDir 'trunk40.gguf'
if (-not $MtpDir)      { $MtpDir      = Join-Path $PackDir 'mtp-rt-iq4nl' }
if (-not $Dflash2Pack) { $Dflash2Pack = Join-Path $PackDir 'qwen4-dflash2.q4_0-selq4.pack' }

foreach ($p in @($strata, $engine, $ranks, $pack, $trunk, $PleGguf)) {
    if (-not $p -or -not (Test-Path $p)) { throw "Required file/directory not found: $p" }
}

$engineArgs = @(
    '--pack', $pack,
    '--native', $trunk,
    '--ple-gguf', $PleGguf,
    '--ple-io', 'direct',
    '--expert-profile', $ranks,
    '--expert-cache', 'auto',
    '--expert-cache-per-layer',
    '--resident-experts',
    '--pool-affinity', $PoolAffinity,
    '--kv', 'int8',
    '--max-context', "$Context",
    '--prompt-cache', "$PromptCache",
    '--prompt-cache-every', "$PromptCacheEvery",
    '--conversation-cache-mib', "$ConversationCacheMiB",
    '--prefill', 'auto'
)

if ($Drafting -eq 'dflash2') {
    if (-not (Test-Path $MtpDir) -or -not (Test-Path $Dflash2Pack)) {
        throw "DFlash2 requires both MtpDir ($MtpDir) and Dflash2Pack ($Dflash2Pack)."
    }
    $engineArgs += @('--mtp', $MtpDir, '--draft', 'dflash2', '--draft-model', $Dflash2Pack, '--draft-tap', 'block-input', '--draft-fallback', 'none', '--spec', '6', '--spec-min-p', '0.5')
} elseif ($Drafting -eq 'mtp') {
    if (-not (Test-Path $MtpDir)) { throw "MTP requires MtpDir ($MtpDir)." }
    $engineArgs += @('--mtp', $MtpDir, '--spec', '4', '--spec-min-p', '0.5')
}

$profilePath = Join-Path $PackDir "profile-$Context-$Drafting.json"
$logPath     = Join-Path $PackDir "strata-$Context-$Drafting.engine.log"

$profileObj = @{
    exe          = $engine
    args         = $engineArgs
    cwd          = Split-Path (Split-Path $strata -Parent) -Parent
    tokenizer    = Join-Path $pack 'tokenizer'
    model_name   = $ModelName
    arch         = 'qwen4exp'
    log          = $logPath
    lib_dirs     = @()
    port         = $Port
    host         = '127.0.0.1'
    drafting     = $Drafting
    effort       = 'high'
    thinking     = 'on'
    reasoning_budget_tokens = 65536
    gpu          = 0
    open_browser = $false
    display_name = $ModelName
}
$profileObj | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $profilePath

Write-Host "Starting $ModelName (ctx=$Context, drafting=$Drafting, affinity=$PoolAffinity, headroom=${HeadroomGiB}GiB) on http://127.0.0.1:$Port/v1 ..."
& $strata serve --profile $profilePath --host 127.0.0.1 --port "$Port" --parallel 1
exit $LASTEXITCODE
