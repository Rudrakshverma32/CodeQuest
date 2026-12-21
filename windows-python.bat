@echo off
rem Called inside the launcher's setlocal scope.
set "PYTHONUTF8=1"
set "CQ_PY=py -3"
py -3 -c "import sys, sqlite3; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 exit /b 0
set "CQ_PY=python"
python -c "import sys, sqlite3; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 exit /b 0
echo Install Python 3.10 or newer with SQLite and Tcl/Tk from https://www.python.org/downloads/windows/
echo Include the Python launcher or add Python to PATH.
exit /b 1
