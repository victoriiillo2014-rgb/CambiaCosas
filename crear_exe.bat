@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   CAMBIACOSAS - CREAR EJECUTABLE
echo ============================================
python --version
if errorlevel 1 (
  echo ERROR: No se encuentra Python 3.12 o superior.
  pause
  exit /b 1
)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 goto error
python -m PyInstaller --noconfirm --clean --onefile --windowed --name CambiaCosas app.py
if errorlevel 1 goto error
echo.
echo LISTO: dist\CambiaCosas.exe
echo Esta version no incluye actualizador.
pause
exit /b 0
:error
echo.
echo ERROR durante la compilacion.
pause
exit /b 1
