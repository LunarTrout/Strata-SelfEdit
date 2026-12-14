@echo off
setlocal
title Strata Qwen 4 SelfEdit 262K
cd /d "%~dp0"
set "STRATA_SELFEDIT_LEASE=1"
set "STRATA_SELFEDIT_HOT=1"
set "STRATA_SELFEDIT_ROOT=%CD%\SelfEditMCP"
set "STRATA_CONFIG=%CD%\SelfEditMCP\lease-server\config-b-8083-fast-262k-kv.json"
powershell.exe -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 8083 -State Listen -ErrorAction SilentlyContinue) { exit 0 }; exit 1"
if errorlevel 1 goto start
echo Live engine log. Closing this window does not stop Strata.
powershell.exe -NoProfile -Command "Get-Content -LiteralPath 'logs/selfedit/lease-fast-262k-kv/engine.log' -Tail 30 -Wait"
exit /b
:start
if not exist "logs\selfedit\lease-fast-262k-kv" mkdir "logs\selfedit\lease-fast-262k-kv"
cd /d "%~dp0Strata\runtime\bin"
python\python.exe -u serve/server.py --engine strata --config "%STRATA_CONFIG%" --host 127.0.0.1 --port 8083
if errorlevel 1 pause
