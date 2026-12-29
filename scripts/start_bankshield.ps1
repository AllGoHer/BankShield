$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env"; Write-Host "Se creó .env. Edita POSTGRES_PASSWORD y vuelve a ejecutar." -ForegroundColor Yellow; exit 1 }
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw "docker compose config falló" }
docker compose up -d --build
if ($LASTEXITCODE -ne 0) { throw "No se pudo iniciar BankShield" }
Write-Host "BankShield solicitado. Verifica servicios con .\scripts\healthcheck.ps1" -ForegroundColor Green
