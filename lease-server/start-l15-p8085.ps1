# Launch the prepared layer-fifteen lease server on port 8085. Nothing here starts automatically; run it
# deliberately, and stop the resident engine first because one model fits the accelerator (GPU is at
# 16 224 of 16 384 MiB).
#
# The earlier version invoked `strata.exe "@config.json"`; the engine's help mentions no @file syntax, so that
# form would have passed a literal argument and failed. This reads the JSON, exports its environment block and
# splats the arguments as the resident process does. Backups: .bak and the config's own .pre-perlayer.bak.

param(
    # Default keeps the prepared port; passing config-l15-p8083-swift.json reuses 8083 so the session's
    # STRATA_TRIAL_SERVER needs no change.
    [string]$Config = "config-l15-p8085.json"
)

$ErrorActionPreference = "Stop"
$config = Join-Path $PSScriptRoot $Config
$data = Get-Content $config -Raw | ConvertFrom-Json
$exe = $data.exe
$cwd = $data.cwd

if (-not (Test-Path $exe)) { throw "engine binary missing: $exe" }

$resident = Get-NetTCPConnection -LocalPort 8083 -State Listen -ErrorAction SilentlyContinue
if ($resident) { Write-Warning "resident engine still listens on 8083; stop it before launching this one." }

$listen = Get-NetTCPConnection -LocalPort $data.port -State Listen -ErrorAction SilentlyContinue
if ($listen) { throw "port $($data.port) already in use" }

foreach ($property in $data.env.PSObject.Properties) {
    Set-Item -Path ("Env:" + $property.Name) -Value $property.Value
}

Push-Location $cwd
try {
    & $exe @($data.args)
}
finally {
    Pop-Location
}
