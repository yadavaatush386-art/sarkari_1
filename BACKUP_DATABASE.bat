@echo off
title SarkariDhaga Backup
cd /d "%~dp0"
python manage.py backup
echo Backup "backups" folder mein save ho gaya.
pause
