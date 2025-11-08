@echo off
REM Share your GPS app with anyone on the internet

echo ============================================================
echo Starting GPS App Internet Sharing
echo ============================================================
echo.

REM Check if ngrok exists
if not exist ngrok.exe (
    echo ERROR: ngrok.exe not found!
    echo.
    echo Please run: setup_ngrok.bat first
    echo.
    pause
    exit /b 1
)

echo Starting Streamlit app...
echo.

REM Start Streamlit in a new window
start "GPS Streamlit App" cmd /k "cd /d "%cd%" && streamlit run app.py"

echo Waiting for Streamlit to start (10 seconds)...
timeout /t 10 /nobreak > nul

echo.
echo Starting ngrok tunnel...
echo.
echo ============================================================
echo YOUR PUBLIC LINK WILL APPEAR BELOW:
echo ============================================================
echo.
echo Look for the "Forwarding" line with https://xxxxx.ngrok-free.app
echo Share that link with anyone!
echo.
echo Press Ctrl+C to stop sharing
echo ============================================================
echo.

ngrok http 8501
