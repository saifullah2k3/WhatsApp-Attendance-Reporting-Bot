# PowerShell script to start Flask server and ngrok tunnel
# Complete deployment script for WhatsApp Bot

Write-Host "🤖 WhatsApp Bot - Deployment Script" -ForegroundColor Cyan
Write-Host "="*60

# Check if virtual environment exists
if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please create one with: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "`n📦 Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Check if .env file exists
if (-not (Test-Path ".\.env")) {
    Write-Host "❌ .env file not found!" -ForegroundColor Red
    Write-Host "Please create .env file with required credentials" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Environment activated" -ForegroundColor Green

# Start Flask server in background
Write-Host "`n🌐 Starting Flask server..." -ForegroundColor Yellow
$flaskProcess = Start-Process -FilePath "python" -ArgumentList "main.py" -PassThru -WindowStyle Hidden
Write-Host "✅ Flask server started (PID: $($flaskProcess.Id))" -ForegroundColor Green

# Wait for Flask to start
Write-Host "`n⏳ Waiting for Flask server to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Test if Flask is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:5000/health" -Method GET -TimeoutSec 5
    Write-Host "✅ Flask server is running!" -ForegroundColor Green
} catch {
    Write-Host "❌ Flask server failed to start" -ForegroundColor Red
    Stop-Process -Id $flaskProcess.Id -Force
    exit 1
}

# Start ngrok tunnel
Write-Host "`n🌍 Starting ngrok tunnel..." -ForegroundColor Yellow
Write-Host "="*60

# Use pyngrok to start tunnel
python -c "from pyngrok import ngrok; import os; os.environ['NGROK_AUTHTOKEN'] = open('.env').read().split('NGROK_AUTHTOKEN=')[1].split('\n')[0]; ngrok.set_auth_token(os.environ['NGROK_AUTHTOKEN']); tunnel = ngrok.connect(5000); print(f'\n🎯 Ngrok Tunnel URL: {tunnel.public_url}'); print(f'📋 Webhook URL: {tunnel.public_url}/webhook\n'); print('='*60); print('✅ Copy the webhook URL above and paste it in Twilio Console'); print('   Path: WhatsApp Sandbox Settings > When a message comes in'); print('='*60); print('\n⚠️  Press Ctrl+C to stop both Flask and ngrok\n'); ngrok_process = ngrok.get_ngrok_process(); ngrok_process.proc.wait()"

# Cleanup on exit
Write-Host "`n🛑 Shutting down..." -ForegroundColor Yellow
Stop-Process -Id $flaskProcess.Id -Force
Write-Host "✅ Flask server stopped" -ForegroundColor Green
Write-Host "✅ Ngrok tunnel closed" -ForegroundColor Green
