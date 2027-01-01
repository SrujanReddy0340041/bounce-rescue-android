@echo off
cd /d "%~dp0"
if not exist "bounce_rescue_release.keystore" (
    echo ERROR: bounce_rescue_release.keystore not found. Run generate_keystore.bat first.
    pause
    exit /b 1
)
if not exist "dist\bounce-rescue-release.aab" (
    echo ERROR: dist\bounce-rescue-release.aab not found. Run build_local.bat first.
    pause
    exit /b 1
)
echo Signing dist\bounce-rescue-release.aab ...
jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 -keystore bounce_rescue_release.keystore dist\bounce-rescue-release.aab bouncerescue
if errorlevel 1 (
    echo Signing failed! Check your password and try again.
    pause
    exit /b 1
)
echo.
echo Verifying signature...
jarsigner -verify dist\bounce-rescue-release.aab
echo.
echo DONE! dist\bounce-rescue-release.aab is signed and ready for Google Play Console!
pause
