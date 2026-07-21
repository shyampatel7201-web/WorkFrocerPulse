# Workforce Pulse - local dev stack launcher (invoked by run-project.bat).
# Uses Start-Process rather than cmd's own "start" builtin - testing showed
# "start" reliably launches .exe targets but is flaky launching .bat targets
# as new console windows, while Start-Process was reliable for both.

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$backendDir = Join-Path $root 'apps\backend'
$frontendDir = Join-Path $root 'apps\frontend'

Write-Host "============================================"
Write-Host " Workforce Pulse - starting local dev stack"
Write-Host "============================================"

# Free ports 8000/5173 if a previous run left a stray server behind.
Write-Host "Checking for stray processes on ports 8000 / 5173 ..."
foreach ($port in 8000, 5173) {
    $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    foreach ($conn in $conns) {
        Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Starting backend (FastAPI on http://127.0.0.1:8000) ..."
Start-Process -FilePath 'cmd.exe' `
    -ArgumentList '/k', 'call', "`"$backendDir\dev-start.bat`"" `
    -WorkingDirectory $backendDir

Write-Host "Starting frontend (Vite on http://localhost:5173) ..."
Start-Process -FilePath 'cmd.exe' `
    -ArgumentList '/k', 'call', "`"$frontendDir\dev-start.bat`"" `
    -WorkingDirectory $frontendDir

Write-Host "Waiting for both servers to come up..."
Start-Sleep -Seconds 6

$chromePaths = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
)
$chrome = $chromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($chrome) {
    Write-Host "Opening Chrome..."
    Start-Process -FilePath $chrome -ArgumentList '--new-window', 'http://localhost:5173'
} else {
    Write-Host "Chrome.exe was not found in the usual install locations."
    Write-Host "Opening http://localhost:5173 in your default browser instead."
    Start-Process 'http://localhost:5173'
}

Write-Host ""
Write-Host "Two console windows are now running the backend and frontend."
Write-Host "This window can be closed - it is not needed after launch."
Write-Host "To stop the servers, close the backend and frontend windows."
