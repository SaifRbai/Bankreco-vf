@echo off
REM ==========================================================
REM  BankReco - Launch both servers (backend + frontend)
REM  Run from project root: scripts\start.bat
REM ==========================================================

setlocal
set "ROOT=%~dp0.."
pushd "%ROOT%" >nul

echo ============================================
echo  BankReco - Launching servers
echo ============================================

echo.
echo [1/2] Starting Django backend (port 8000)...
start "BankReco Backend" cmd /k "cd /d %ROOT%\backend && call venv\Scripts\activate.bat && python manage.py runserver"

echo.
echo [2/2] Starting React frontend (port 5173)...
start "BankReco Frontend" cmd /k "cd /d %ROOT%\frontend && npm run dev"

echo.
echo ============================================
echo  Both servers are starting up
echo  Backend  : http://localhost:8000
echo  Frontend : http://localhost:5173
echo ============================================

timeout /t 3 >nul
start http://localhost:5173

popd >nul
endlocal
