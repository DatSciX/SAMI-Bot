@echo off
cd /d "%~dp0"
py run-local-chat.py
if errorlevel 1 (
  python run-local-chat.py
  if errorlevel 1 (
    echo.
    echo Python could not start the chatbot server.
    echo Install Python 3, then try again.
    pause
  )
)
