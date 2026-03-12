@echo off
title Job Auto Applier - Saudi Arabia
cls
echo.
echo  ========================================
echo   JOB AUTO APPLIER - Saudi Arabia
echo   Starting application...
echo  ========================================
echo.

cd /d "%~dp0"

:: Kill any existing processes
taskkill /F /IM python.exe 2>nul
taskkill /F /IM node.exe 2>nul
timeout /t 2 /nobreak >nul

:: Start backend
echo [1/3] Starting backend server...
start "Job Applier Backend" /min cmd /c "cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000"
timeout /t 5 /nobreak >nul

:: Start frontend
echo [2/3] Starting frontend...
start "Job Applier Frontend" /min cmd /c "cd frontend && npm run dev"
timeout /t 8 /nobreak >nul

:: Open browser
echo [3/3] Opening application in browser...
start http://localhost:5173

echo.
echo  ========================================
echo   Application is running!
echo   Close this window to stop
echo  ========================================
echo.
echo  Press any key to stop all servers...
pause >nul

taskkill /F /IM python.exe 2>nul
taskkill /F /IM node.exe 2>nul
exit
