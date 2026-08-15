@echo off
REM Activates the virtual environment (if present) and runs pytest.

cd /d "%~dp0"

if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo No virtual environment found at .\venv - continuing with system Python.
)

python -m pytest -v
pause
