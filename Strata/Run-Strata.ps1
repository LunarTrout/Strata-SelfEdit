param([string]$Config = 'config/signal2-262k.json')
$ErrorActionPreference = 'Stop'
$settings = Get-Content (Join-Path $PSScriptRoot 'settings.json') -Raw | ConvertFrom-Json
$config = if ([IO.Path]::IsPathRooted($Config)) { $Config } else { Join-Path $PSScriptRoot $Config }
$logs = Join-Path $PSScriptRoot 'logs'
$run = Join-Path $PSScriptRoot 'run'
if (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 8080 is already occupied. Close the existing Strata (or Lapilli) window first.'
}
foreach ($dir in @($logs, $run)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$effective = Join-Path $run "engine-$stamp.json"

# Paths in the template are relative to this folder, so the bundle can be moved as a whole. They are made absolute
# here, once, in the effective config the engine reads: the engine's own working directory is runtime/bin and it must
# never be asked to interpret a path relative to the template.
function Resolve-TemplatePath([string]$value) {
    if ([string]::IsNullOrWhiteSpace($value)) { return $value }
    if ([IO.Path]::IsPathRooted($value)) { return $value }
    return (Join-Path $PSScriptRoot $value)
}
$options = Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
foreach ($name in @('exe', 'cwd', 'tokenizer', 'log')) {
    if ($null -ne $options.$name) { $options.$name = Resolve-TemplatePath ([string]$options.$name) }
}
$pathArgs = @('--pack', '--native', '--ple-gguf', '--expert-profile', '--mtp', '--loop-adapter', '--draft-model', '--mtp-draft-vocab')
$resolvedArgs = @()
for ($i = 0; $i -lt $options.args.Count; $i++) {
    $arg = [string]$options.args[$i]
    if ($i -gt 0 -and $pathArgs -contains [string]$options.args[$i - 1]) { $arg = Resolve-TemplatePath $arg }
    $resolvedArgs += $arg
}
$options.args = $resolvedArgs
$options.log = Join-Path $logs "engine-native-$stamp.log"
[IO.File]::WriteAllText($effective, ($options | ConvertTo-Json -Depth 30), [Text.UTF8Encoding]::new($false))

$engineDir = Resolve-TemplatePath ([string]$options.cwd)
$arguments = @((Join-Path $engineDir 'serve/server.py'), '--engine', 'strata', '--config', $effective,
    '--host', '127.0.0.1', '--port', '8080')
if ($settings.engine_slot_save) {
    $slots = Join-Path $PSScriptRoot 'data/engine-slots'
    New-Item -ItemType Directory -Force -Path $slots | Out-Null
    $arguments += @('--slot-save-path', $slots)
}
Set-Location -LiteralPath $engineDir
Write-Host "Strata http://127.0.0.1:8080/v1 | Close this window to stop | Logs: $logs"
$ErrorActionPreference = 'Continue'
& (Join-Path $engineDir 'python/python.exe') @arguments 2>&1 |
    ForEach-Object { if ($_ -is [System.Management.Automation.ErrorRecord]) { $_.ToString() } else { $_ } } |
    Tee-Object -FilePath (Join-Path $logs "engine-$stamp.log")
exit $LASTEXITCODE
