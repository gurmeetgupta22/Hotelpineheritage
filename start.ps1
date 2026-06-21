# Hotel Grand Lumiere - Startup Script
# Run this from the HotelQr root directory

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Hotel Grand Lumiere - Starting Up     " -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$backendPath = "$PSScriptRoot\backend"
Set-Location $backendPath

# Seed the database if it doesn't exist
if (-not (Test-Path "$backendPath\hotel.db")) {
    Write-Host "Setting up database with sample data..." -ForegroundColor Green
    py seed.py
    Write-Host ""
}

Write-Host "Starting FastAPI backend server..." -ForegroundColor Green
Write-Host ""
Write-Host "Access your app at:" -ForegroundColor Cyan
Write-Host "  Website:   http://localhost:8000"          -ForegroundColor White
Write-Host "  Rooms:     http://localhost:8000/static/rooms.html"   -ForegroundColor White
Write-Host "  Menu:      http://localhost:8000/static/menu.html"    -ForegroundColor White
Write-Host "  Admin:     http://localhost:8000/admin/login.html"    -ForegroundColor White
Write-Host "  API Docs:  http://localhost:8000/docs"    -ForegroundColor White
Write-Host ""
Write-Host "Admin credentials: admin / admin123" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Gray
Write-Host ""

py -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
