@echo off
title Strata inkling-2-mini-SQ-10
cd /d "C:\Programs\Strata\control"
"C:\Programs\Strata\control\python\python.exe" "C:\Programs\Strata\control\serve\server.py" "--engine" "strata" "--config" "C:\Programs\Strata\control\strata-inkling-2-mini-sq-10.json" "--port" "8080" "--open"
if errorlevel 1 pause
