# Starts the SelfEdit lease server on port 8082 with every runtime log under StrataPortable/logs/selfedit.
# Usage: powershell -NoProfile -File C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\start-lease-server.ps1
$ErrorActionPreference = "Stop"
$Root = "C:/Users/epicc/Desktop/StrataPortable"
$Log = "$Root/logs/selfedit/lease"
New-Item -ItemType Directory -Force -Path $Log | Out-Null
$env:STRATA_SELFEDIT_LEASE = "1"
$env:STRATA_SELFEDIT_HOT = "1"
$env:STRATA_SELFEDIT_ROOT = "$Root/SelfEditMCP"
$python = "$Root/Strata/runtime/bin/python/python.exe"
$arguments = @("-u", "serve/server.py", "--engine", "strata",
               "--config", "$Root/SelfEditMCP/lease-server/config-hot-8192.json",
               "--host", "127.0.0.1", "--port", "8082")
Start-Process -FilePath $python -ArgumentList $arguments `
    -WorkingDirectory "$Root/Strata/runtime/bin" -WindowStyle Hidden `
    -RedirectStandardOutput "$Log/server.out.log" -RedirectStandardError "$Log/server.err.log"
Write-Host "lease server starting; logs: $Log"
