@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" build_windows.py
if errorlevel 1 echo Build failed. Check the messages above.
pause
