@echo off
chcp 65001 >nul
echo ================================================
echo Alexa x Local LLM Integration System - Startup Script
echo ================================================
echo.

REM Move to script directory
cd /d %~dp0

echo [1/4] Checking Ollama server status...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] Ollama is already running
) else (
    echo [X] Ollama is not running
    echo.
    echo Please start Ollama:
    echo   1. Open Command Prompt or PowerShell
    echo   2. Run 'ollama serve'
    echo.
    pause
    exit /b 1
)

echo.
echo [2/4] Starting Flask server...
start "Alexa Flask Server" cmd /k "venv\Scripts\python.exe alexa_skill_server.py"
echo [OK] Flask server started

echo.
echo [3/4] Waiting 5 seconds...
timeout /t 5 /nobreak >nul

echo.
echo [4/4] Starting ngrok...
start "ngrok Tunnel" cmd /k "ngrok http 5000"
echo [OK] ngrok started

echo.
echo ================================================
echo Startup complete!
echo ================================================
echo.
echo Next steps:
echo   1. Check the HTTPS URL in the ngrok window
echo      Example: https://xxxxx-xxxxx.ngrok-free.dev
echo.
echo   2. If URL changed, update in Alexa Developer Console:
echo      https://developer.amazon.com/alexa/console/ask
echo      -^> Endpoint -^> Default Region
echo      -^> Enter new URL/alexa and save
echo.
echo   3. Test by talking to Alexa:
echo      "Alexa, open my assistant"
echo.
echo To stop the server, close the opened windows.
echo.
pause
