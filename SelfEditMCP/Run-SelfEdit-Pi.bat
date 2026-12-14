@echo off
setlocal
rem Retained for existing shortcuts. Activates the validated Strata leader.
call "%~dp0..\Run-Strata-Leader-Adapter.bat"
exit /b %errorlevel%
