@echo off
REM ==========================================================
REM  BankReco - First-time setup (backend only)
REM  Run from project root: scripts\setup.bat
REM ==========================================================

setlocal
set "ROOT=%~dp0.."
pushd "%ROOT%\backend" >nul

echo ============================================
echo  BankReco - Backend installation
echo ============================================

echo.
echo [1/5] Creating virtual environment and .env...
python -m venv venv
call venv\Scripts\activate.bat
if not exist .env (
    copy "..\.env.example" ".env" >nul
    echo .env created from .env.example - edit it later if you need SMTP or PostgreSQL.
)

echo.
echo [2/5] Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo [3/5] Applying database migrations...
python manage.py makemigrations
python manage.py migrate

echo.
echo [4/5] Loading bank products catalog (20 products)...
python manage.py loaddata apps/products/fixtures/products_initial.json

echo.
echo [5/5] Seeding demo accounts and ML recommendations...
python manage.py seed_demo

echo.
echo ============================================
echo  Setup complete.
echo  Next:  scripts\start.bat
echo  Then open http://localhost:5173
echo ============================================

popd >nul
endlocal
pause
