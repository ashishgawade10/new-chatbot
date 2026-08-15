@echo off
REM Activates the virtual environment (if present) and runs the Flask server.

cd /d "%~dp0"

if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo No virtual environment found at .\venv - continuing with system Python.
)

python run.py
pause
