@echo off
setlocal
powershell.exe -NoProfile -File "%~dp0start-wsl.ps1" %*
if errorlevel 1 (
  pause
  exit /b 1
)
exit /b 0
