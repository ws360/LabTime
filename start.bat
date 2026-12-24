@echo off
rem Gets the latest service data from GitHub, then starts the app.
cd /d "%~dp0"
git pull --ff-only
if errorlevel 1 echo Could not update. Starting with the data already on this PC.
.venv\Scripts\python.exe app.py
pause
