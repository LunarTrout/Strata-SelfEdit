@echo off
setlocal
cd /d "%~dp0.."
set "STRATA_TRIAL_SERVER=http://127.0.0.1:8083"
set "STRATA_TRIAL_MODEL=qwen4-35b-a3b-q4km"
"%USERPROFILE%\Desktop\pi-windows-x64 (1)\pi.exe" --offline --model selfedit/qwen4-35b-a3b-q4km --session-id 7e5451ef-bf82-4081-a4c1-3838e78fb932 --name "Qwen 4 SelfEdit" --thinking max --no-context-files %*


