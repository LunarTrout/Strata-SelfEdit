@echo off
cd /d C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP
set STRATA_TRIAL_SERVER=http://127.0.0.1:8083
set PYTHONIOENCODING=utf-8
"C:\Users\epicc\Desktop\StrataPortable\Strata\runtime\bin\python\python.exe" -u tools\caa_eval.py --alpha -1.0 --suite fail3 --max-cases 3 --max-seconds 3000 --tag f3a1 > trials\harness\f3a1.log 2>&1
