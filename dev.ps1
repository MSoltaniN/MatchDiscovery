$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
foreach ($port in @(8000, 5173)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        throw "Port $port is already in use. Stop the old server once before starting development mode."
    }
}
if (!(Test-Path ".venv/Scripts/python.exe")) { python -m venv .venv; Check-Exit }
$python = Join-Path $PSScriptRoot ".venv/Scripts/python.exe"
& $python -m pip install -r backend/requirements.txt
Check-Exit
& $python -m alembic upgrade head
Check-Exit
Push-Location frontend
try { npm.cmd install; Check-Exit } finally { Pop-Location }
$backend = Start-Process -FilePath $python -ArgumentList @("-m","uvicorn","backend.app.main:app","--host","127.0.0.1","--port","8000","--reload","--reload-dir","backend") -WorkingDirectory $PSScriptRoot -NoNewWindow -PassThru
try {
    Write-Host "Development dashboard: http://127.0.0.1:5173"
    Write-Host "Use another terminal for git pull origin main."
    Push-Location frontend
    try { npm.cmd run dev -- --strictPort } finally { Pop-Location }
} finally {
    if (!$backend.HasExited) { taskkill.exe /PID $backend.Id /T /F | Out-Null }
}
