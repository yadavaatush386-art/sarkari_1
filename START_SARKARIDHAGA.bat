@echo off
title SarkariDhaga Server
cd /d "%~dp0"
echo SarkariDhaga shuru ho raha hai... Browser mein khulega: http://127.0.0.1:8000
echo Is window ko band na karein (band karne se website band ho jayegi).
start "" http://127.0.0.1:8000
python manage.py serve
pause
