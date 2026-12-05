@echo off
title SarkariDhaga - First Time Setup
cd /d "%~dp0"
echo ==============================================
echo   SarkariDhaga - First Time Setup
echo ==============================================
python --version >nul 2>&1
if errorlevel 1 (
  echo Python nahi mila. Pehle https://www.python.org/downloads/ se Python 3.11+ install karein.
  echo Install karte samay "Add python.exe to PATH" ko zaroor tick karein. Phir ye file dobara chalayein.
  pause
  exit /b 1
)
echo [1/3] Libraries install ho rahi hain...
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Install fail hua. Internet check karein aur dobara try karein.
  pause
  exit /b 1
)
echo [2/3] Database ban raha hai...
python manage.py init
echo [3/3] Admin account banayein (ye aapka Super Admin hoga).
python manage.py createadmin
echo.
echo Setup poora hua! Ab START_SARKARIDHAGA.bat par double-click karein.
pause
