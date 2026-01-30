#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script to recreate BAT files in correct format"""

# start_alexa_llm.bat content
start_alexa_llm_content = """@echo off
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
start "Alexa Flask Server" cmd /k "venv\\Scripts\\python.exe alexa_skill_server.py"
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
"""

# start_alexa_llm_full.bat content
start_alexa_llm_full_content = """@echo off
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
start "Alexa Flask Server" cmd /k "venv\\Scripts\\python.exe alexa_skill_server.py"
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
"""

# stop_alexa_llm.bat content
stop_alexa_llm_content = """@echo off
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
"""

# Create files
files = {
    'start_alexa_llm.bat': start_alexa_llm_content,
    'start_alexa_llm_full.bat': start_alexa_llm_full_content,
    'stop_alexa_llm.bat': stop_alexa_llm_content
}

for filename, content in files.items():
    # Normalize line endings to CRLF
    content = content.replace('\r\n', '\n').replace('\n', '\r\n')

    # Write with Shift-JIS encoding
    with open(filename, 'w', encoding='shift_jis', newline='') as f:
        f.write(content)

    print(f'[OK] Created {filename}')

print('\nDone! You can now run the bat files.')
