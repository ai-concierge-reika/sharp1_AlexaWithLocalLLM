@echo off
chcp 65001 >nul
echo ================================================
echo Alexa x Local LLM Integration System - Stop Script
echo ================================================
echo.

echo [1/3] Stopping Flask server...
taskkill /FI "WINDOWTITLE eq Alexa Flask Server*" /F 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [OK] Flask server stopped
) else (
    echo [X] Flask server is not running
)

echo.
echo [2/3] Stopping ngrok...
taskkill /FI "WINDOWTITLE eq ngrok Tunnel*" /F 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [OK] ngrok stopped
) else (
    echo [X] ngrok is not running
)

echo.
echo [3/3] Stopping Ollama server...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="0" (
    taskkill /IM ollama.exe /F 2>nul
    echo [OK] Ollama server stopped
) else (
    echo [X] Ollama is not running
)

echo.
echo ================================================
echo All services stopped
echo ================================================
echo.
pause
