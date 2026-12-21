@echo off
setlocal
cd /d "%~dp0" || exit /b 1
call windows-python.bat
if errorlevel 1 goto failed
if not exist "windows_start.py" goto missing
if not exist "content\courses.json" goto missing
%CQ_PY% -X utf8 windows_start.py %*
if errorlevel 1 goto failed
exit /b 0
:missing
echo Right-click the ZIP and choose Extract All before starting CodeQuest.
:failed
pause
exit /b 1
