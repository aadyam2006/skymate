@echo off
title Allow SkyMate Through Windows Firewall
echo =====================================================================
echo    Allowing SkyMate Port 8000 Through Windows Firewall
echo =====================================================================
echo.
netsh advfirewall firewall add rule name="SkyMate Port 8000" dir=in action=allow protocol=TCP localport=8000
echo.
echo Done! Your phone can now connect via http://192.168.1.218:8000 when on the same Wi-Fi.
pause
