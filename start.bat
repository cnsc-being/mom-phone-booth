@echo off
rem Windows: double-click this file to launch the Meditation Photo Booth.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 server.py) else (python server.py)
if errorlevel 1 (
  echo.
  echo The booth could not start. If Python is missing, install it from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH" during setup, then run this file again.
  pause
)
