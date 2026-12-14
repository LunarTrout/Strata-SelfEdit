# Second, isolated lease server on port 8083 (own logs, own adapter files) so
# experiments are not starved by whatever agent run is using 8082.
$ErrorActionPreference = "Stop"
$Root = "C:/Users/epicc/Desktop/StrataPortable"
$Log = "$Root/logs/selfedit/lease-fast-262k-kv"
New-Item -ItemType Directory -Force -Path $Log | Out-Null
$env:STRATA_SELFEDIT_LEASE = "1"
$env:STRATA_SELFEDIT_HOT = "1"
$env:STRATA_SELFEDIT_ROOT = "$Root/SelfEditMCP"
$python = "$Root/Strata/runtime/bin/python/python.exe"
$arguments = @("-u", "serve/server.py", "--engine", "strata",
               "--config", "$Root/SelfEditMCP/lease-server/config-b-8083-fast-262k-kv.json",
               "--host", "127.0.0.1", "--port", "8083")
Start-Process -FilePath $python -ArgumentList $arguments `
    -WorkingDirectory "$Root/Strata/runtime/bin" -WindowStyle Hidden `
    -RedirectStandardOutput "$Log/server.out.log" -RedirectStandardError "$Log/server.err.log"
Write-Host "lease-B starting on 8083; logs: $Log"
