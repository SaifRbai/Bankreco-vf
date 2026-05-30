@echo off
REM ==========================================================
REM  BankReco - First-time frontend setup (npm install)
REM  Run from project root: scripts\setup_frontend.bat
REM ==========================================================

setlocal
set "ROOT=%~dp0.."
pushd "%ROOT%\frontend" >nul

echo ============================================
echo  BankReco - Frontend installation
echo ============================================
echo.
echo Running npm install (may take 1-2 minutes)...
call npm install

echo.
echo ============================================
echo  Frontend ready.
echo  Run scripts\start.bat from project root.
echo ============================================

popd >nul
endlocal
pause
