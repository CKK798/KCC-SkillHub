@echo off
cd /d "%~dp0"
py -3 -c "import sys; sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 (
  py -3 app.py
  goto end
)
python -c "import sys; sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 (
  python app.py
  goto end
)
echo Python 3.9 or newer was not found. Install it from https://www.python.org/downloads/
echo On Windows, enable "Add python.exe to PATH" during installation, then run this file again.
:end
echo.
echo SkillHub has stopped. If the port is in use, close the other SkillHub instance and retry.
pause
