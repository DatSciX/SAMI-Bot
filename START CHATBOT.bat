@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys" >nul 2>&1
  if not errorlevel 1 (
    py -3 run-local-chat.py
    if errorlevel 1 pause
    exit /b
  )
)
where python >nul 2>&1
if errorlevel 1 (
  echo Python 3 was not found. Install Python 3 and try again.
  pause
  exit /b 1
)
python run-local-chat.py
if errorlevel 1 pause
