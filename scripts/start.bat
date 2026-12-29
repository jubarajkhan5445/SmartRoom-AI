@echo off
cd /d "%~dp0.."
if not exist .venv (echo Run scripts\install.bat first & pause & exit /b 1)
.venv\Scripts\python app.py
pause
