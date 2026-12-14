$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$log = Join-Path $root 'logs\selfedit\lease-fast-262k\engine.log'
$base = 'http://127.0.0.1:8083'
$Host.UI.RawUI.WindowTitle = 'Strata Qwen 4 SelfEdit 262K'
if (!(Get-NetTCPConnection -LocalPort 8083 -State Listen -ErrorAction SilentlyContinue)) {
    & (Join-Path $PSScriptRoot 'start-lease-server-fast-262k.ps1')
    $until = (Get-Date).AddMinutes(4)
    while (!(Test-Path -LiteralPath $log) -and (Get-Date) -lt $until) {
        Start-Sleep -Seconds 1
    }
} else {
    $health = Invoke-RestMethod "$base/health" -TimeoutSec 5
    if ($health.model -ne 'qwen4-35b-a3b-q4km' -or $health.max_context -ne 262144) {
        throw 'Port 8083 is occupied by a different Strata profile.'
    }
}
Write-Host "Strata SelfEdit: $base. Closing this monitor leaves the server running."
Get-Content -LiteralPath $log -Tail 30 -Wait
