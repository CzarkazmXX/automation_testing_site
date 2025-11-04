@echo off
echo ========================================
echo E-Commerce Demo - Complete Setup
echo ========================================
echo.

cd ..

echo Step 1: Creating virtual environment...
if not exist venv (
    python -m venv venv
)

echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat

echo Step 3: Installing main dependencies...
pip install -r requirements.txt

echo Step 4: Installing test dependencies...
pip install -r tests\requirements-test.txt

echo Step 5: Installing Playwright browsers...
playwright install chromium

echo Step 6: Initializing database...
python run.py --init-db --seed-db

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the application:
echo   venv\Scripts\activate
echo   python run.py
echo.
echo To run tests (in a new terminal):
echo   venv\Scripts\activate
echo   cd tests
echo   pytest --headed
echo.
pause
