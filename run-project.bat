@echo off
REM Workforce Pulse - one-click local launcher.
REM Starts the backend (FastAPI, :8000) and frontend (Vite, :5173) each in
REM their own console window, waits for them to boot, then opens the
REM dashboard in Google Chrome.

setlocal
set "ROOT=%~dp0"

echo ============================================
echo  Workforce Pulse - starting local dev stack
echo ============================================

REM Free ports 8000/5173 if a previous run left a stray server behind
REM (this bit us once during development - a leftover Vite process kept
REM serving a stale bundle from an earlier port). Safe: only kills
REM whatever process is actually bound to these exact ports.
echo Checking for stray processes on ports 8000 / 5173 ...
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":8000 .*LISTENING"') do taskkill /F /PID %%p >nul 2>&1
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":5173 .*LISTENING"') do taskkill /F /PID %%p >nul 2>&1

echo Starting backend (FastAPI on http://127.0.0.1:8000) ...
start "Workforce Pulse - Backend" cmd /k call "%ROOT%apps\backend\dev-start.bat"

echo Starting frontend (Vite on http://localhost:5173) ...
start "Workforce Pulse - Frontend" cmd /k call "%ROOT%apps\frontend\dev-start.bat"

echo Waiting for both servers to come up...
timeout /t 6 /nobreak >nul

set "CHROME_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME_PATH%" set "CHROME_PATH=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME_PATH%" set "CHROME_PATH=%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"

if exist "%CHROME_PATH%" (
    echo Opening Chrome...
    start "" "%CHROME_PATH%" --new-window "http://localhost:5173"
) else (
    echo Chrome.exe was not found in the usual install locations.
    echo Opening http://localhost:5173 in your default browser instead.
    start "" "http://localhost:5173"
)

echo.
echo Two console windows are now running the backend and frontend.
echo Close this window any time - it is not needed after launch.
echo To stop the servers, close the "Workforce Pulse - Backend" and
echo "Workforce Pulse - Frontend" windows.
endlocal
