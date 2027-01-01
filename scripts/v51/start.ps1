# Pass the same arguments as pi.py. Keep the PowerShell session and PATH intact.
$ErrorActionPreference = 'Stop'
$entry = Join-Path $PSScriptRoot 'pi.py'
if (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue) {
    & python.exe -B -X utf8 -u $entry @args
} elseif (Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue) {
    & py.exe -3 -B -X utf8 -u $entry @args
} else {
    throw 'Install 64-bit Python 3.11 or newer, or use the bundled control\python\python.exe with pi.py.'
}
exit $LASTEXITCODE
