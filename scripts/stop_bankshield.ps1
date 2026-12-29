$ErrorActionPreference = "Stop"
docker compose stop
if ($LASTEXITCODE -ne 0) { throw "No se pudo detener BankShield" }
Write-Host "Servicios detenidos. Los volúmenes persistentes se conservaron." -ForegroundColor Green
