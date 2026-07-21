@echo off
REM Starts the FastAPI backend from wherever this file lives (portable via %~dp0).
cd /d "%~dp0"
set "PYTHONPATH=%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [Workforce Pulse] Backend virtual environment not found at .venv\Scripts\python.exe
    echo Run: python -m venv .venv  then  .venv\Scripts\python.exe -m pip install -r requirements.txt
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

echo.
echo [Workforce Pulse] Backend process exited.
pause
