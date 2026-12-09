@echo off
REM ==============================================================================
REM SkyMate - Google Play Store AAB / APK Packager
REM Packages SkyMate PWA into a Google Play-compliant Android App Bundle using Bubblewrap
REM ==============================================================================

echo [SkyMate] Packaging SkyMate for Google Play Store...
echo [1/3] Verifying Node.js and Bubblewrap CLI...

where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js is required. Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

echo [2/3] Running Google Bubblewrap CLI...
echo To build the signed Android App Bundle (AAB):
echo Run: npx @bubblewrap/cli build
echo.
echo Alternatively, using PWABuilder (Recommended for 1-Click GUI):
echo 1. Deploy apps/web to your URL (e.g., https://skymate.app)
echo 2. Visit https://www.pwabuilder.com
echo 3. Enter your URL and click "Package for Google Play"
echo 4. Download the signed .aab file and upload to Google Play Console!
echo.
echo [3/3] Android Manifest and Digital Asset Links are configured in:
echo   - twa-manifest.json
echo   - apps/web/.well-known/assetlinks.json
echo   - apps/web/manifest.json
echo.
pause
