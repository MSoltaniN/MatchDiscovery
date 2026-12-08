$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
if (!(Test-Path ".venv/Scripts/python.exe")) { python -m venv .venv; Check-Exit }
$python = Join-Path $PSScriptRoot ".venv/Scripts/python.exe"
& $python -m pip install -r backend/requirements.txt
Check-Exit
& $python -m alembic upgrade head
Check-Exit
Push-Location frontend
try { npm.cmd install; Check-Exit; npm.cmd run build; Check-Exit } finally { Pop-Location }
Write-Host "Open http://127.0.0.1:8000"
& $python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
