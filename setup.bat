@echo off
REM GPS Multipath Mitigation Setup Script for Windows
REM This script installs all dependencies and tests the system

echo ============================================================
echo GPS Multipath Mitigation - Setup
echo ESE 525 Project - Fall 2025
echo ============================================================
echo.

echo Installing required packages...
echo.
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Failed to install dependencies
    echo Please check your Python and pip installation
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Running system tests...
echo ============================================================
echo.

python test_system.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: System tests failed
    echo Please review the error messages above
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo To run the application, execute:
echo    streamlit run app.py
echo.
echo Or simply run: run_app.bat
echo.
pause
