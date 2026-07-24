@echo off
REM AutoMerger Pro Runner Script
REM This script runs the AutoMerger Pro application

setlocal enabledelayedexpansion

REM Check for Python installation
python --version > nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Set up virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate
    python -m pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

REM Run the application
python -m src.main_app %*

REM Handle errors
if errorlevel 1 (
    echo Application exited with an error
    pause
)

deactivate
endlocal