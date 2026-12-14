@echo off
setlocal
title Strata Swift Qwen 4 SelfEdit 512K
cd /d "%~dp0"
set "STRATA_SELFEDIT_LEASE=1"
set "STRATA_SELFEDIT_HOT=1"
set "STRATA_SELFEDIT_ROOT=%CD%\SelfEditMCP"
set "STRATA_CONFIG=%CD%\SelfEditMCP\lease-server\config-swift-l23-p8083.json"
set "STRATA_LOGDIR=logs\selfedit\lease-swift-l23-8083"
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
set "SWIFT_MODEL=%CD%\models\qwen4\Swift-Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS"
set "SWIFT_PACK=%CD%\models\qwen4\pack-swift-gsq-rco-iq3xxs"
if not exist "%CD%\models\qwen4\Qwen4-35B-A3B-ple.gguf" (
    echo Missing the shared Qwen4 PLE table.
    pause
    exit /b 1
)
rem The downloaded shard is needed only to (re)build the trunk and the pack; once the pack is marked ready the
rem engine runs from the derived files alone, so its absence must not stop a start.
if not exist "%SWIFT_PACK%\.selfedit-volta-pack-ready" (
    if not exist "%SWIFT_MODEL%-00001-of-00002.gguf" goto missing_shard
    echo Preparing a standalone Swift trunk and native Strata pack...
    "Strata\runtime\bin\python\python.exe" "SelfEditMCP\lease-server\prepare-swift-trunk.py" "%SWIFT_MODEL%-00001-of-00002.gguf" "%SWIFT_MODEL%-strata-trunk.gguf"
    if errorlevel 1 (
        pause
        exit /b 1
    )
    "Strata\runtime\bin\python\python.exe" "SelfEditMCP\lease-server\convert-swift-iq1m.py" "%SWIFT_MODEL%-strata-trunk.gguf" "%SWIFT_MODEL%-00001-of-00002.gguf"
    if errorlevel 1 (
        pause
        exit /b 1
    )
    "Strata\runtime\bin\python\python.exe" "Strata\runtime\bin\tools\iq_pack.py" --gguf "%SWIFT_MODEL%-strata-trunk.gguf" --out "%SWIFT_PACK%" --compat-bf16
    if errorlevel 1 (
        pause
        exit /b 1
    )
    type nul > "%SWIFT_PACK%\.selfedit-volta-pack-ready"
)
"Strata\runtime\bin\python\python.exe" "SelfEditMCP\lease-server\prepare-swift-expert-index.py" "%SWIFT_MODEL%-strata-trunk.gguf" "%SWIFT_PACK%"
if errorlevel 1 (
    pause
    exit /b 1
)
if not exist "%STRATA_LOGDIR%" mkdir "%STRATA_LOGDIR%"
cd /d "%~dp0Strata\runtime\bin"
python\python.exe -u serve/server.py --engine strata --config "%STRATA_CONFIG%" --host 127.0.0.1 --port 8083
if errorlevel 1 pause
exit /b %errorlevel%
:missing_shard
echo Missing Swift trunk shard in models\qwen4.
pause
exit /b 1
