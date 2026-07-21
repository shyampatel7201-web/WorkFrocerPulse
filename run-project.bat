@echo off
REM Workforce Pulse - one-click local launcher.
REM Thin wrapper: the real logic lives in run-project.ps1 (uses
REM PowerShell's Start-Process, which proved more reliable than cmd's own
REM "start" builtin for spawning the backend/frontend console windows).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-project.ps1"
