@echo off
REM Quick Start Script for E-Commerce Demo

echo ========================================
echo E-Commerce Demo - Quick Start Setup
echo ========================================
echo.

echo Step 1: Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo Step 2: Activating virtual environment...
call venv\Scriptsctivate.bat

echo Step 3: Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo Step 4: Installing Playwright browsers...
playwright install chromium
if errorlevel 1 (
    echo ERROR: Failed to install Playwright browsers
    pause
    exit /b 1
)

echo Step 5: Initializing and seeding database...
python run.py --init-db --seed-db
if errorlevel 1 (
    echo ERROR: Failed to initialize database
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the application:
echo   python run.py
echo.
echo To run tests (in a new terminal):
echo   cd tests
echo   pip install -r requirements-test.txt
echo   pytest --headed
echo.
echo To view documentation:
echo   README.md - Project overview
echo   docs/BUG_CATALOG.md - Bug documentation
echo.
pause
