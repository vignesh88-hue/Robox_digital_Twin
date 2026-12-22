@echo off
rem Double-click: starts the RoboX dashboard in Ubuntu and opens it in the browser. Close this window to end it.
cd /d "%~dp0"
start "" cmd /c "timeout /t 4 >nul & start http://localhost:8026"
wsl -d Ubuntu-24.04 -- bash scripts/robot.sh dashboard
pause
