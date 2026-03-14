
Copy

@echo off
title Product Display System

start "Backend API :8001" cmd /k "cd /d D:\projects\product-display\backend && venv\Scripts\activate && uvicorn main:app --host 0.0.0.0 --port 8001 --reload"

timeout /t 3 /nobreak >nul

start "Client :5175" cmd /k "cd /d D:\projects\product-display\client && npm run dev"

timeout /t 2 /nobreak >nul

start "Admin :5176" cmd /k "cd /d D:\projects\product-display\admin && npm run dev"

echo.
echo All services started!
echo.
echo Client : http://192.168.0.109:5175
echo Admin  : http://192.168.0.109:5176
echo API    : http://192.168.0.109:8001/docs
echo.
pause
