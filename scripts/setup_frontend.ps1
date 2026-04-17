$ErrorActionPreference = "Stop"

$frontendPath = "apps/frontend"
Set-Location $frontendPath

if (!(Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Created apps/frontend/.env from .env.example"
}

npm install
Write-Host "Frontend setup complete."
Write-Host "Start app with: cd apps/frontend ; npm run dev"
