$ErrorActionPreference = "Continue"
Write-Host "=== BANKSHIELD CONTAINERS ===" -ForegroundColor Cyan
docker compose ps
Write-Host "`n=== ENDPOINTS ===" -ForegroundColor Cyan
foreach ($url in @("http://localhost:8081/overview","http://localhost:3000/api/health")) {
  try { $r=Invoke-WebRequest -Uri $url -TimeoutSec 5 -UseBasicParsing; Write-Host "$url -> $($r.StatusCode)" -ForegroundColor Green }
  catch { Write-Host "$url -> no disponible" -ForegroundColor Yellow }
}
