@echo off
title Habit Analyzer Launcher

echo Starting Backend...
start "Backend" cmd /k "cd Backend && call venv\Scripts\activate && uvicorn main:app --reload"

timeout /t 2 >nul

echo Starting Frontend...
start "Frontend" cmd /k "cd Frontend && python manage.py runserver 8001"

echo.
echo ===================================
echo Habit Analyzer Started!
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:8001
echo ===================================

pause