@echo off
REM Quick Setup for Sharing Your GPS App with Anyone on the Internet
REM This script helps you install and configure ngrok

echo ============================================================
echo GPS App Internet Sharing Setup with ngrok
echo ============================================================
echo.

echo Step 1: Downloading ngrok for Windows...
echo.

REM Check if ngrok already exists
if exist ngrok.exe (
    echo ngrok is already downloaded!
    goto :configure
)

echo Please follow these steps:
echo.
echo 1. Open your browser and go to: https://ngrok.com/download
echo 2. Download ngrok for Windows
echo 3. Extract the ngrok.exe file to this folder:
echo    %cd%
echo.
echo After downloading, press any key to continue...
pause > nul

:configure
echo.
echo ============================================================
echo Step 2: Sign up for free ngrok account
echo ============================================================
echo.
echo 1. Go to: https://dashboard.ngrok.com/signup
echo 2. Sign up (it's FREE)
echo 3. After signup, go to: https://dashboard.ngrok.com/get-started/your-authtoken
echo 4. Copy your authtoken
echo.

set /p NGROK_TOKEN="Paste your authtoken here and press Enter: "

if "%NGROK_TOKEN%"=="" (
    echo No token provided. Please run this script again.
    pause
    exit /b 1
)

echo.
echo Configuring ngrok with your token...
ngrok config add-authtoken %NGROK_TOKEN%

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Failed to configure ngrok
    echo Make sure ngrok.exe is in this folder: %cd%
    pause
    exit /b 1
)

echo.
echo ============================================================
echo SUCCESS! ngrok is configured!
echo ============================================================
echo.
echo Now run: share_app_online.bat
echo.
pause
