@echo off
echo ========================================
echo Restarting AiYX Backend Service
echo ========================================

echo.
echo [1/3] Stopping existing backend process...
taskkill /F /PID 94912 >nul 2>&1
if %errorlevel% == 0 (
    echo OK - Backend process stopped
) else (
    echo INFO - No running backend process found
)

timeout /t 2 >nul

echo.
echo [2/3] Checking port 18088...
netstat -ano | findstr :18088 | findstr LISTENING >nul
if %errorlevel% == 0 (
    echo Cleaning up port 18088...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :18088 ^| findstr LISTENING') do taskkill /F /PID %%a >nul 2>&1
    timeout /t 2 >nul
) else (
    echo OK - Port 18088 is free
)

echo.
echo [3/3] Starting new backend service...
cd backend
start "AiYX Backend" cmd /k "python -m ayx_growth_intel.api.main"

timeout /t 3 >nul

echo.
echo ========================================
echo Backend service started successfully
echo ========================================
echo.
echo Config Center: http://127.0.0.1:18088
echo Frontend: http://127.0.0.1:15179
echo.
echo Please refresh your browser to see changes
echo Press any key to close...
pause >nul
