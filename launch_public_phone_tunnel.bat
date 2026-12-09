@echo off
title SkyMate - Online & Public Mobile Server
echo =====================================================================
echo       SkyMate 1-Click Launch (Backend Server + Cloudflare Tunnel)
echo =====================================================================
echo.
echo [1/2] Starting SkyMate Python Server on port 8000...
start "SkyMate Backend Server" python backend/app/server_flask.py

echo Waiting for backend server to initialize...
timeout /t 3 /nobreak >nul

echo.
echo [2/2] Launching Cloudflare Public Mobile Tunnel...
echo.
echo Look for your "https://xxxx.trycloudflare.com" link below:
echo =====================================================================
echo.
npx -y cloudflared tunnel --url http://127.0.0.1:8000
pause
