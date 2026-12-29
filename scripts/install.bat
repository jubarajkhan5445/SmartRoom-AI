@echo off
cd /d "%~dp0.."
if not exist .venv python -m venv .venv || goto fail
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt || goto fail
.venv\Scripts\python config.py || goto fail
echo Done. Now run scripts\start.bat
pause
exit /b 0
:fail
echo Installation failed. Read the message above.
pause
exit /b 1
