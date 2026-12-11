@echo off
rem PersonalAI console launcher - double-click this file to start the GUI
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" "open.py"
) else (
    start "" pythonw "open.py"
)
exit /b 0
