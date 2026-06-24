@echo off
setlocal

python --version >nul 2>&1 || (
    echo Python not found. Install Python 3.10+ and add to PATH.
    pause
    exit /b 1
)

pip install --upgrade --no-cache-dir "discord.py>=2.0" aiohttp
if errorlevel 1 (
    echo Installation failed. Check internet connection.
    pause
    exit /b 1
)

python -c "import discord, aiohttp" >nul 2>&1 || (
    echo Verification failed.
    pause
    exit /b 1
)

echo Done.
pause
