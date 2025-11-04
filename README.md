# E-Commerce Demo with Intentional Bugs

A full-featured e-commerce web application built with Flask and Python, intentionally designed with 14 realistic bugs to demonstrate the power and value of automated testing with Playwright.

> **Note**: This is a demonstration application with intentional bugs for educational and testing showcase purposes. Do NOT use in production.

## Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Features](#features)
- [Intentional Bugs](#intentional-bugs)
- [Setup Instructions](#setup-instructions)
- [Running the Application](#running-the-application)
- [Running Tests](#running-tests)
- [Value Proposition](#value-proposition)
- [Bug Details](#bug-details)
- [Screenshots](#screenshots)
- [License](#license)

## Overview

This e-commerce demo is a fully functional online shopping application that includes product browsing, cart management, and checkout functionality. However, it contains **14 carefully crafted bugs** that represent real-world issues commonly found in web applications.

### Purpose

This application serves multiple purposes:

1. **Testing Demonstration**: Showcases Playwright's ability to detect and verify complex bugs
2. **Educational Resource**: Teaches developers about common web application vulnerabilities
3. **Sales Tool**: Demonstrates the ROI of automated testing
4. **Training Platform**: Helps QA teams practice bug detection and test writing

### What Makes This Different

Unlike toy applications or simple demos, this e-commerce site contains:
- **Realistic bugs** that actually occur in production systems
- **Varied bug types**: Security vulnerabilities, race conditions, business logic errors, UX issues
- **Complex scenarios**: Multi-step workflows, concurrent operations, edge cases
- **Complete test coverage**: Every bug has corresponding Playwright tests that verify its existence

## Tech Stack

### Backend
- **Flask 3.0.0** - Python web framework
- **SQLAlchemy** - Database ORM
- **SQLite** - Database (for demo simplicity)
- **Flask-Login** - User authentication
- **Python 3.8+**

### Frontend
- **HTML5** with Jinja2 templates
- **Bootstrap 5** - CSS framework
- **JavaScript (Vanilla)** - Client-side interactions
- **Bootstrap Icons** - Icon library

### Testing
- **Playwright 1.40.0** - Browser automation and testing
- **pytest 7.4.3** - Test framework
- **pytest-playwright** - Playwright integration for pytest
- **pytest-asyncio** - Async test support
- **Faker 20.1.0** - Test data generation

## Project Structure

```
ecommerce-demo/
│
├── app/                          # Application code
│   ├── __init__.py              # Flask app initialization
│   ├── routes.py                # URL routes and view functions (most bugs here)
│   ├── models.py                # Database models
│   ├── database.py              # Database initialization and seeding
│   │
│   ├── templates/               # HTML templates
│   │   ├── base.html           # Base template
│   │   ├── index.html          # Product listing (Bug #1)
│   │   ├── product.html        # Product detail
│   │   ├── cart.html           # Shopping cart
│   │   ├── checkout.html       # Checkout page (Bug #11)
│   │   ├── confirmation.html   # Order confirmation
│   │   └── login.html          # Login page (Bug #14)
│   │
│   └── static/                 # Static files
│       └── js/
│           └── cart.js         # Cart functionality (Bug #5)
│
├── tests/                       # Playwright test suite
│   ├── conftest.py             # Pytest configuration and fixtures
│   ├── test_product_browsing.py    # Tests for bugs #1, #2
│   ├── test_cart_operations.py     # Tests for bugs #3, #4, #5, #6
│   ├── test_checkout_flow.py       # Tests for bugs #7, #8, #10, #11
│   ├── test_inventory_bugs.py      # Tests for bug #9
│   ├── test_race_conditions.py     # Tests for bug #12
│   ├── README.md               # Test suite documentation
│   └── QUICK_START.md          # Quick start guide
│
├── docs/                        # Documentation
│   └── BUG_CATALOG.md          # Comprehensive bug documentation
│
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
├── pytest.ini                   # Pytest configuration
└── README.md                    # This file
```

## Features

### For Customers

- **Product Browsing**
  - View products by category
  - Search products by name
  - View product details with pricing and stock info
  - Responsive product cards with images

- **Shopping Cart**
  - Add products to cart
  - Update quantities
  - Remove items
  - Persistent cart (session-based)
  - Real-time cart total calculations

- **Checkout**
  - Guest checkout (no registration required)
  - Shipping address collection
  - Tax calculation
  - Order number generation
  - Order confirmation page

- **User Accounts**
  - User registration (in models)
  - Login/logout functionality
  - Order history (partially implemented)

### For Testers

- **14 Intentional Bugs** covering:
  - Security vulnerabilities (XSS, SQL Injection, plain text passwords)
  - Race conditions (cart, inventory, order numbers)
  - Business logic errors (payment processing, tax calculation)
  - Data integrity issues (negative quantities, overselling)
  - UX problems (session timeout, validation issues)

- **Comprehensive Test Suite**
  - 30+ Playwright tests
  - Tests for positive and negative scenarios
  - Race condition testing with multiple browsers
  - Clear test documentation
  - Organized by feature area

## Intentional Bugs

This application contains 14 carefully crafted bugs:

| # | Bug Name | Severity | Category | Test File |
|---|----------|----------|----------|-----------|
| 1 | Search XSS Vulnerability | Critical | Security | `test_product_browsing.py` |
| 2 | Price Display Inconsistency | Medium | UI/UX | `test_product_browsing.py` |
| 3 | Race Condition - Duplicate Cart Items | High | Concurrency | `test_cart_operations.py` |
| 4 | Negative Quantity Bug | High | Validation | `test_cart_operations.py` |
| 5 | Cart Total Calculation Error | Medium | Business Logic | `test_cart_operations.py` |
| 6 | Session Cart Loss | Medium | Session | `test_cart_operations.py` |
| 7 | Email Validation Missing | High | Validation | `test_checkout_flow.py` |
| 8 | Double Submit Creates Duplicates | Critical | Idempotency | `test_checkout_flow.py` |
| 9 | Inventory Race Condition | Critical | Concurrency | `test_inventory_bugs.py` |
| 10 | Payment Failure Creates Order | Critical | Business Logic | `test_checkout_flow.py` |
| 11 | Tax Calculation Error (80% vs 8%) | High | Business Logic | `test_checkout_flow.py` |
| 12 | Order Number Collision | High | Concurrency | `test_race_conditions.py` |
| 13 | Password Not Hashed | Critical | Security | `models.py` (code inspection) |
| 14 | SQL Injection Vulnerability | Critical | Security | `routes.py:163` (code inspection) |

**See [docs/BUG_CATALOG.md](docs/BUG_CATALOG.md) for comprehensive bug documentation.**

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for cloning)

### Step 1: Clone or Download

```bash
# If using Git
git clone <repository-url>
cd ecommerce-demo

# Or download and extract the ZIP file
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
# Install application dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Step 4: Initialize Database

```bash
# Initialize database and seed with sample data
python run.py --seed-db
```

This will:
- Create the SQLite database
- Create necessary tables
- Seed with 20 sample products across 4 categories
- Create 3 test users (Bug #13: passwords in plain text)

**Test Users:**
- Email: `test@example.com` / Password: `password123`
- Email: `admin@example.com` / Password: `admin123`
- Email: `demo@example.com` / Password: `demo123`

### Step 5: Verify Installation

```bash
# Check Python version
python --version

# Check if Playwright is installed
playwright --version

# List installed packages
pip list
```

## Running the Application

### Start the Server

```bash
# Default: Runs on http://localhost:5000
python run.py

# Custom port
python run.py --port 8000
```

You should see:
```
Starting server on http://localhost:5000
Press Ctrl+C to stop
```

### Access the Application

Open your web browser and navigate to:
- **Home Page**: http://localhost:5000
- **Login Page**: http://localhost:5000/login
- **Cart**: http://localhost:5000/cart
- **Checkout**: http://localhost:5000/checkout (requires items in cart)

### Stop the Server

Press `Ctrl+C` in the terminal where the server is running.

## Running Tests

The test suite includes comprehensive Playwright tests that verify all features and detect all 14 bugs.

### Quick Start - Run All Tests

```bash
# Navigate to tests directory
cd tests

# Run all tests with browser visible
pytest --headed

# Run in headless mode (faster, for CI/CD)
pytest
```

### Run Specific Test Files

```bash
# Product browsing tests (Bugs #1, #2)
pytest test_product_browsing.py --headed

# Cart operation tests (Bugs #3, #4, #5, #6)
pytest test_cart_operations.py --headed

# Checkout flow tests (Bugs #7, #8, #10, #11)
pytest test_checkout_flow.py --headed

# Inventory tests (Bug #9)
pytest test_inventory_bugs.py --headed

# Race condition tests (Bug #12)
pytest test_race_conditions.py --headed
```

### Run Specific Tests

```bash
# Run single test
pytest test_cart_operations.py::test_add_to_cart_rapid_clicks_creates_duplicates --headed

# Run tests with specific marker
pytest -m bug --headed              # Only bug tests
pytest -m race_condition --headed   # Only race condition tests
pytest -m "not slow" --headed       # Skip slow tests
```

### Test Output Options

```bash
# Verbose output
pytest -v --headed

# Show print statements
pytest -s --headed

# Generate HTML report
pytest --html=report.html --self-contained-html

# Run with multiple workers (parallel)
pytest -n auto
```

### Important Notes

1. **Server Must Be Running**: Tests expect the application to be running at http://localhost:5000
2. **Fresh Database**: Tests use `fresh_database` fixture to reset data before each test
3. **Slow Tests**: Some tests (like Bug #6) take 100+ seconds due to intentional delays
4. **Race Conditions**: Race condition tests may occasionally pass due to timing - run multiple times

### Test Results

After running tests, you'll see output like:

```
tests/test_product_browsing.py::test_search_xss_vulnerability PASSED
⚠ BUG #1 CONFIRMED: XSS vulnerability detected - search input not sanitized

tests/test_cart_operations.py::test_add_to_cart_rapid_clicks_creates_duplicates PASSED
⚠ BUG #3 CONFIRMED: Race condition allows duplicate cart items

tests/test_checkout_flow.py::test_tax_calculation_error PASSED
⚠ BUG #11 CONFIRMED: Tax calculated at 80% instead of 8%
```

## Value Proposition

### Why This Demo Matters

This e-commerce demo demonstrates the **critical value of automated testing** in real-world applications:

#### 1. Bug Detection That Manual Testing Misses

**Race Conditions**: Manual testers cannot reliably reproduce bugs like:
- Duplicate cart items from rapid clicks (Bug #3)
- Inventory overselling with concurrent users (Bug #9)
- Order number collisions (Bug #12)

**Automated tests** execute these scenarios consistently, every time.

#### 2. Security Vulnerability Detection

Critical security issues that might slip through code review:
- XSS vulnerabilities (Bug #1)
- SQL Injection (Bug #14)
- Plain text passwords (Bug #13)

**Automated security tests** ensure these vulnerabilities are caught before production.

#### 3. Business Logic Verification

Complex business rules that are easy to get wrong:
- Payment processing order (Bug #10): Orders shouldn't be created if payment fails
- Tax calculation (Bug #11): 80% vs 8% - massive business impact
- Email validation (Bug #7): Cannot contact customers without valid emails

**Automated tests** verify business logic is implemented correctly.

#### 4. ROI of Test Automation

**Cost of Manual Testing:**
- 30+ test scenarios
- 15-30 minutes per full regression test
- $50/hour QA engineer
- **Cost per regression**: $12.50 - $25

**Cost with Automation:**
- 5 minutes for complete test run
- Runs on every code change
- Catches bugs immediately
- **Cost per regression**: ~$0 (after initial investment)

**Break-even**: After 40-80 test runs, automation pays for itself.

#### 5. Confidence in Refactoring

With comprehensive test coverage:
- Developers can refactor with confidence
- Changes don't introduce new bugs
- Regressions are caught immediately
- Faster development cycles

### Real-World Impact

These bugs represent **actual issues** found in production systems:

- **E-commerce site**: Lost $500K due to tax calculation error (Bug #11)
- **Online marketplace**: Oversold concert tickets due to race condition (Bug #9)
- **SaaS platform**: Data breach from SQL injection (Bug #14)
- **Retail site**: 30% cart abandonment from session timeout (Bug #6)

**Automated testing prevents these costly mistakes.**

## Bug Details

### Severity Levels

- **Critical** (6 bugs): Security vulnerabilities, data breaches, major financial impact
  - XSS (Bug #1)
  - Double Submit (Bug #8)
  - Inventory Race Condition (Bug #9)
  - Payment Processing (Bug #10)
  - Plain Text Passwords (Bug #13)
  - SQL Injection (Bug #14)

- **High** (5 bugs): Significant impact on UX, data integrity, or operations
  - Duplicate Cart Items (Bug #3)
  - Negative Quantity (Bug #4)
  - Email Validation (Bug #7)
  - Tax Calculation (Bug #11)
  - Order Number Collision (Bug #12)

- **Medium** (3 bugs): Affect UX or data display but don't prevent core functionality
  - Price Display (Bug #2)
  - Cart Calculation (Bug #5)
  - Session Timeout (Bug #6)

### Bug Categories

**Security (3 bugs)**
- Bug #1: XSS Vulnerability
- Bug #13: Plain Text Passwords
- Bug #14: SQL Injection

**Concurrency/Race Conditions (3 bugs)**
- Bug #3: Duplicate Cart Items
- Bug #9: Inventory Overselling
- Bug #12: Order Number Collision

**Business Logic (4 bugs)**
- Bug #5: Cart Calculation Error
- Bug #8: Double Submit
- Bug #10: Payment Processing Order
- Bug #11: Tax Calculation Error

**Validation (2 bugs)**
- Bug #4: Negative Quantity
- Bug #7: Email Validation

**UX/Session (2 bugs)**
- Bug #2: Price Display
- Bug #6: Session Timeout

## Screenshots

### Home Page - Product Listing
```
[Screenshot Placeholder]
- Product cards with images, prices, stock status
- Search bar (demonstrates Bug #1 - XSS)
- Category filter dropdown
```

### Product Detail Page
```
[Screenshot Placeholder]
- Product information
- Price display (demonstrates Bug #2 - inconsistent decimals)
- Add to Cart button
- Stock availability
```

### Shopping Cart
```
[Screenshot Placeholder]
- Cart items with quantities
- Update and remove functionality
- Cart total (demonstrates Bug #5 - calculation errors)
- Proceed to Checkout button
```

### Checkout Page
```
[Screenshot Placeholder]
- Customer information form
- Email field (demonstrates Bug #7 - no validation)
- Subtotal, tax (demonstrates Bug #11 - 80% tax!), and total
- Place Order button (demonstrates Bug #8 - double submit)
```

### Login Page
```
[Screenshot Placeholder]
- Email and password fields
- Login form (demonstrates Bug #14 - SQL injection)
- Note: Passwords stored in plain text (Bug #13)
```

## How to Use This Demo

### For Sales/Demo Purposes

1. **Show the Application**: Browse products, add to cart, demonstrate checkout
2. **Explain the Bugs**: "This looks like a normal e-commerce site, but it has 14 hidden bugs"
3. **Run the Tests**: Execute Playwright tests and watch them detect each bug
4. **Show the Value**: Discuss how manual testing would miss these issues
5. **Present ROI**: Calculate time/cost savings of automated testing

### For Training Purposes

1. **Code Review**: Have students identify bugs by reading code
2. **Test Writing**: Practice writing Playwright tests for each bug
3. **Bug Fixing**: Have students fix bugs and verify with tests
4. **Security Training**: Discuss security implications of bugs #1, #13, #14

### For Technical Evaluation

1. **Review Code**: Examine `app/routes.py` for bug implementations
2. **Study Tests**: See how Playwright tests verify each bug
3. **Run Test Suite**: Execute tests and review results
4. **Read Documentation**: Study `docs/BUG_CATALOG.md` for detailed analysis

## Educational Value

### What You'll Learn

**Testing Concepts:**
- End-to-end testing with Playwright
- Race condition testing with multiple browser contexts
- Async testing with pytest-asyncio
- Test organization and fixtures
- Page object patterns

**Security:**
- XSS vulnerabilities and prevention
- SQL injection attacks and parameterized queries
- Password hashing best practices
- Input validation importance

**Software Engineering:**
- Race conditions and atomic operations
- Idempotency in web applications
- Database transactions and locking
- Floating-point arithmetic issues
- Session management

**Business Logic:**
- Payment processing order
- Inventory management
- Order processing workflows
- Tax calculation implementation

## Troubleshooting

### Application Won't Start

**Error**: `ModuleNotFoundError: No module named 'flask'`
- **Solution**: Install dependencies: `pip install -r requirements.txt`

**Error**: `Address already in use`
- **Solution**: Port 5000 is in use. Use different port: `python run.py --port 8000`

### Tests Fail to Connect

**Error**: `Connection refused` or `Failed to connect to localhost:5000`
- **Solution**: Make sure application is running: `python run.py`

### Database Errors

**Error**: `OperationalError: no such table`
- **Solution**: Initialize database: `python run.py --seed-db`

**Error**: `IntegrityError: UNIQUE constraint failed`
- **Solution**: Delete `ecommerce.db` and re-seed: `python run.py --seed-db`

### Playwright Issues

**Error**: `Executable doesn't exist`
- **Solution**: Install browsers: `playwright install chromium`

**Error**: Tests pass but should fail
- **Solution**: Database might have incorrect state. Tests use `fresh_database` fixture to reset.

## Contributing

This is a demo application for educational purposes. If you find issues or want to suggest improvements:

1. Document the issue clearly
2. Explain the educational value
3. Provide example tests if applicable
4. Consider the impact on existing tests

## Roadmap

Potential additions to the demo:

- [ ] Additional bugs (payment processing, API issues)
- [ ] More complex race conditions
- [ ] API testing examples
- [ ] Performance testing scenarios
- [ ] Accessibility testing
- [ ] Mobile responsive testing
- [ ] Screenshot comparison tests
- [ ] Video recording of test runs
- [ ] CI/CD pipeline examples
- [ ] Docker containerization

## FAQ

**Q: Can I use this in production?**
A: NO. This application contains intentional security vulnerabilities and bugs. It is for educational/demo purposes only.

**Q: How do I fix the bugs?**
A: See `docs/BUG_CATALOG.md` for detailed fix instructions for each bug.

**Q: Why are some tests marked as slow?**
A: Bug #6 requires waiting 100+ seconds for session expiration. Use `-m "not slow"` to skip.

**Q: Do the tests always fail?**
A: No - the tests PASS when they successfully detect the bugs. They verify the bugs exist.

**Q: Can I add more products?**
A: Yes, modify `app/database.py` and run `python run.py --seed-db` again.

**Q: How do I reset the database?**
A: Delete `ecommerce.db` file and run `python run.py --seed-db`

## Technical Requirements

### Minimum Requirements
- Python 3.8+
- 2GB RAM
- 500MB disk space
- Modern web browser (Chrome/Chromium)

### Recommended
- Python 3.10+
- 4GB RAM
- 1GB disk space
- Fast internet (for Playwright browser downloads)

## License

MIT License

Copyright (c) 2024

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Disclaimer

This application is intentionally vulnerable and contains bugs for educational and demonstration purposes. Do not:
- Deploy to production
- Connect to the internet without firewall protection
- Store real customer data
- Use for actual e-commerce transactions
- Expose to untrusted networks

The maintainers are not responsible for any misuse of this software.

## Contact

For questions, issues, or feedback about this demo:
- Review the documentation in `docs/BUG_CATALOG.md`
- Check the test suite documentation in `tests/README.md`
- Review the code comments for implementation details

## Acknowledgments

This demo was created to showcase:
- The power of Playwright for end-to-end testing
- Common web application vulnerabilities and bugs
- Best practices in test automation
- The value proposition of automated testing

Technologies used:
- Flask & SQLAlchemy for backend
- Playwright for testing
- Bootstrap for UI
- Pytest for test framework

---

**Remember**: This is a demonstration application with intentional bugs. The bugs are the feature, not the bug!

For comprehensive bug documentation, see [docs/BUG_CATALOG.md](docs/BUG_CATALOG.md).

For test documentation, see [tests/README.md](tests/README.md).
