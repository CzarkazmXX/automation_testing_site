"""
Pytest configuration and fixtures for Playwright tests
"""
import pytest
from playwright.sync_api import sync_playwright
import subprocess
import time
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture(scope="session")
def base_url():
    """Base URL for the application"""
    return "http://localhost:5000"

@pytest.fixture(scope="session", autouse=True)
def flask_app(base_url):
    """Start Flask application for testing"""
    # Start the Flask app in a subprocess
    env = os.environ.copy()
    env['FLASK_ENV'] = 'testing'
    
    process = subprocess.Popen(
        [sys.executable, 'run.py'],
        cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        env=env
    )
    
    # Wait for app to start
    time.sleep(3)
    
    yield
    
    # Cleanup
    process.terminate()
    process.wait()

@pytest.fixture(scope="function")
def browser():
    """Create a browser instance"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()

@pytest.fixture(scope="function")
def page(browser, base_url):
    """Create a new page for each test"""
    context = browser.new_context()
    page = context.new_page()
    page.goto(base_url)
    yield page
    context.close()
