@echo off
REM Markdown Notes Organizer - Quick Start Script for Windows

echo ╔═══════════════════════════════════════════════════════╗
echo ║   Markdown Notes Organizer - Quick Start             ║
echo ╚═══════════════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo Error: Failed to install dependencies
    exit /b 1
)

REM Run the application
echo.
echo Starting application...
python app.py
