@echo off
chcp 65001 >nul
echo ================================================
echo ngrok URL Check Tool
echo ================================================
echo.

REM Check if ngrok is running
tasklist /FI "IMAGENAME eq ngrok.exe" 2>NUL | find /I /N "ngrok.exe">NUL
if "%ERRORLEVEL%"=="1" (
    echo X ngrok is not running
    echo.
    echo Please start ngrok and run this again.
    echo.
    pause
    exit /b 1
)

echo Getting URL from ngrok API...
echo.

REM Call ngrok API with PowerShell and get HTTPS URL
for /f "delims=" %%i in ('powershell -Command "(Invoke-RestMethod -Uri http://localhost:4040/api/tunnels).tunnels | Where-Object {$_.proto -eq 'https'} | Select-Object -ExpandProperty public_url"') do set NGROK_URL=%%i

if defined NGROK_URL (
    echo ================================================
    echo ngrok Public URL:
    echo ================================================
    echo.
    echo %NGROK_URL%
    echo.
    echo ================================================
    echo URL for Alexa Developer Console:
    echo ================================================
    echo.
    echo %NGROK_URL%/alexa
    echo.
    echo ================================================
    echo.
    echo Enter this URL in the Alexa Developer Console endpoint settings.
    echo https://developer.amazon.com/alexa/console/ask
    echo.
) else (
    echo X Failed to get ngrok URL
    echo.
    echo ngrok may not be fully started yet.
    echo Please wait a moment and try again.
    echo.
)

pause
