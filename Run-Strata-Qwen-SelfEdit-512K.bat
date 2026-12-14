@echo off
setlocal
title Strata Qwen 4 SelfEdit 512K
cd /d "%~dp0"
set "STRATA_SELFEDIT_LEASE=1"
set "STRATA_SELFEDIT_HOT=1"
set "STRATA_SELFEDIT_ROOT=%CD%\SelfEditMCP"
set "STRATA_CONFIG=%CD%\SelfEditMCP\lease-server\config-l23-p8083.json"
set "STRATA_LOGDIR=logs\selfedit\lease-l23-8083"
powershell.exe -NoProfile -Command "if (Get-NetTCPConnection -LocalPort 8083 -State Listen -ErrorAction SilentlyContinue) { exit 0 }; exit 1"
if errorlevel 1 goto start
echo Port 8083 is occupied. No new server will be started.
if not exist "%STRATA_LOGDIR%\engine.log" (
    pause
    exit /b
)
powershell.exe -NoProfile -Command "Get-Content -LiteralPath '%STRATA_LOGDIR%\engine.log' -Tail 30 -Wait"
exit /b
:start
if not exist "%STRATA_LOGDIR%" mkdir "%STRATA_LOGDIR%"
cd /d "%~dp0Strata\runtime\bin"
python\python.exe -u serve/server.py --engine strata --config "%STRATA_CONFIG%" --host 127.0.0.1 --port 8083
if errorlevel 1 pause
