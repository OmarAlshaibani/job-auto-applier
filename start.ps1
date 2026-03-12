Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Job Auto Applier - Starting..." -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/3] Installing backend dependencies..." -ForegroundColor Yellow
Set-Location backend
pip install -r requirements.txt 2>&1 | Out-Null
Set-Location ..

Write-Host "[2/3] Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
npm install 2>&1 | Out-Null
Set-Location ..

Write-Host "[3/3] Starting servers..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Backend: http://localhost:8000" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Green
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; uvicorn main:app --reload --host 0.0.0.0 --port 8000"
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

Write-Host "Both servers starting! Open http://localhost:5173" -ForegroundColor Cyan
