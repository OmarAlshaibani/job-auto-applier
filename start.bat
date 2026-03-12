@echo off
echo ==========================================
echo   Job Auto Applier - Starting...
echo ==========================================
echo.

echo [1/3] Installing backend dependencies...
cd backend
pip install -r requirements.txt
cd ..

echo.
echo [2/3] Installing frontend dependencies...
cd frontend
call npm install
cd ..

echo.
echo [3/3] Starting servers...
echo.
echo Backend will run at: http://localhost:8000
echo Frontend will run at: http://localhost:5173
echo API docs at: http://localhost:8000/docs
echo.

start "Backend" cmd /k "cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak > nul
start "Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo Both servers are starting!
echo Open http://localhost:5173 in your browser
pause
