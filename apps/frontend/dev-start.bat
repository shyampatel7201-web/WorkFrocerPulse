@echo off
REM Starts the Vite frontend from wherever this file lives (portable via %~dp0).
cd /d "%~dp0"

if not exist "node_modules" (
    echo [Workforce Pulse] node_modules not found - running npm install first...
    call npm install
)

call npm run dev

echo.
echo [Workforce Pulse] Frontend process exited.
pause
