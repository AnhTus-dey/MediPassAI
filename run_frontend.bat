@echo off
echo ====================================
echo   Starting MediPass AI Frontend
echo ====================================
echo.

cd frontend

if not exist node_modules (
    echo Installing dependencies...
    call npm install
) else (
    echo Dependencies already installed
)

echo.
echo ====================================
echo   Frontend Ready!
echo   Server: http://localhost:3000
echo   Backend: http://localhost:8000
echo ====================================
echo.

npm run dev

pause
