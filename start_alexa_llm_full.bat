@echo off
chcp 65001 >nul
echo ================================================
echo Alexa x Local LLM Integration System - Full Startup
echo ================================================
echo.

REM Move to script directory
cd /d %~dp0

echo [1/4] Starting Ollama server...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] Ollama is already running
) else (
    echo -^> Starting Ollama...
    start "Ollama Server" cmd /k "ollama serve"
    echo [OK] Ollama server started
    echo -^> Waiting for Ollama initialization (10 seconds)...
    timeout /t 10 /nobreak >nul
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
echo All services started!
echo ================================================
echo.
echo Opened windows:
echo   - Ollama Server: LLM server
echo   - Alexa Flask Server: Alexa request handler
echo   - ngrok Tunnel: External tunnel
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
echo To stop the server, close all opened windows.
echo.
pause
