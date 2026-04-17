$ErrorActionPreference = "Stop"

$backendPath = "apps/backend"
Set-Location $backendPath

if (!(Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Created apps/backend/.env from .env.example"
}

if (!(Test-Path ".venv")) {
  python -m venv .venv
}

$pythonExe = ".venv\Scripts\python.exe"
& $pythonExe -m pip install --upgrade pip
& $pythonExe -m pip install -r requirements-dev.txt
& $pythonExe -m scripts.prepare_db
& $pythonExe -m scripts.seed_demo

Write-Host "Backend setup complete."
Write-Host "Start server with: cd apps/backend ; .venv\Scripts\python -m uvicorn app.main:app --reload"
