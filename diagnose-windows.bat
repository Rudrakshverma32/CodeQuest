@echo off
setlocal
cd /d "%~dp0" || exit /b 1
call windows-python.bat
if errorlevel 1 goto failed
%CQ_PY% -X utf8 tools\diagnose.py --output diagnostic-windows.json
if errorlevel 1 goto failed
echo Report saved in diagnostic-windows.json
pause
exit /b 0
:failed
pause
exit /b 1
