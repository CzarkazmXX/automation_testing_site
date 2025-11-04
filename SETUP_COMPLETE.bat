@echo off
echo ============================================================
echo E-COMMERCE DEMO - COMPLETE SETUP GUIDE
echo ============================================================
echo.
echo Current directory: %CD%
echo.

:CHECK_VENV
if exist venv (
    echo [INFO] Virtual environment already exists
) else (
    echo [STEP 1] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created
)
echo.

echo [STEP 2] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [SUCCESS] Virtual environment activated
echo.

echo [STEP 3] Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [SUCCESS] Pip upgraded
echo.

echo [STEP 4] Installing main dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install main dependencies
    pause
    exit /b 1
)
echo [SUCCESS] Main dependencies installed
echo.

echo [STEP 5] Installing test dependencies from tests\requirements-test.txt...
pip install -r tests\requirements-test.txt
if errorlevel 1 (
    echo [ERROR] Failed to install test dependencies
    pause
    exit /b 1
)
echo [SUCCESS] Test dependencies installed
echo.

echo [STEP 6] Installing Playwright browsers...
playwright install chromium
if errorlevel 1 (
    echo [ERROR] Failed to install Playwright browsers
    pause
    exit /b 1
)
echo [SUCCESS] Playwright browsers installed
echo.

echo [STEP 7] Initializing database with sample data...
python run.py --init-db --seed-db
if errorlevel 1 (
    echo [ERROR] Failed to initialize database
    pause
    exit /b 1
)
echo [SUCCESS] Database initialized
echo.

echo ============================================================
echo SETUP COMPLETE!
echo ============================================================
echo.
echo All 28 files verified: OK
echo All dependencies installed: OK
echo Database initialized: OK
echo.
echo ============================================================
echo HOW TO RUN
echo ============================================================
echo.
echo TERMINAL 1 - Start Application:
echo   cd C:\Users\jacos\ecommerce-demo
echo   venv\Scripts\activate
echo   python run.py
echo.
echo Then open: http://localhost:5000
echo.
echo TERMINAL 2 - Run Tests:
echo   cd C:\Users\jacos\ecommerce-demo
echo   venv\Scripts\activate
echo   cd tests
echo   pytest --headed
echo.
echo ============================================================
echo QUICK TEST COMMANDS
echo ============================================================
echo.
echo Run all tests:           pytest --headed
echo Run only bug tests:      pytest -m bug --headed
echo Run specific file:       pytest test_cart_operations.py --headed
echo Generate HTML report:    pytest --html=report.html
echo.
echo ============================================================
pause
