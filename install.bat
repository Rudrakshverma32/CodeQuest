@echo off
setlocal
cd /d "%~dp0" || exit /b 1
call windows-python.bat
if errorlevel 1 goto failed
%CQ_PY% -X utf8 windows_start.py --check
if errorlevel 1 goto failed
echo Run START CODEQUEST.bat or use start.bat 9001 to choose a port.
pause
exit /b 0
:failed
pause
exit /b 1
