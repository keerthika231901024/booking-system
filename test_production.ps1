# Test Production Configuration Locally
# Run this script to test your app with Gunicorn before deploying

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  PRODUCTION TEST - GUNICORN SERVER" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if gunicorn is installed
try {
    python -m pip show gunicorn | Out-Null
    Write-Host "✓ Gunicorn is installed" -ForegroundColor Green
} catch {
    Write-Host "✗ Installing Gunicorn..." -ForegroundColor Yellow
    python -m pip install gunicorn
}

# Set environment variables
$env:FLASK_ENV = "production"
$env:SECRET_KEY = "test-production-secret-key-12345"
$env:PORT = "8000"

Write-Host "`nEnvironment Variables Set:" -ForegroundColor Cyan
Write-Host "  FLASK_ENV = production" -ForegroundColor Gray
Write-Host "  PORT = 8000" -ForegroundColor Gray

Write-Host "`nStarting Gunicorn server..." -ForegroundColor Yellow
Write-Host "Access your app at: http://localhost:8000`n" -ForegroundColor Green

# Run Gunicorn
gunicorn app:app --bind 0.0.0.0:8000 --workers 2 --log-level info
