@echo off
setlocal
cd /d "%~dp0"
py -3 ea.py %*
if errorlevel 1 python ea.py %*
endlocal
