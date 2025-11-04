# E-Commerce Demo - Test Suite

Comprehensive Playwright test suite for the e-commerce demo application, including tests for all major features and known bugs.

## Test Files

### 1. **conftest.py**
Pytest configuration and fixtures including:
- `base_url`: Base URL fixture (http://localhost:5000)
- `browser_context`: Browser context with proper viewport
- `page`: Page fixture for test interactions
- `second_page`: Second page fixture for race condition testing
- `fresh_database`: Resets database before each test
- Helper functions:
  - `create_test_user()`: Create test users
  - `add_product_to_db()`: Add products to database
  - `get_product_stock()`: Get current stock
  - `get_order_count()`: Get order count
  - `get_orders_by_number()`: Find orders by order number

### 2. **test_product_browsing.py**
Tests for product browsing functionality:
- ✓ `test_product_listing_displays`: Verify products display correctly
- ✓ `test_product_detail_page`: Navigate to and view product details
- ⚠ **BUG #1** `test_search_xss_vulnerability`: XSS in search (`<script>alert('XSS')</script>`)
- ⚠ **BUG #2** `test_price_display_inconsistency`: Inconsistent decimal places in prices
- ✓ `test_category_filtering`: Filter products by category
- ✓ `test_search_functionality`: Search for products
- ✓ `test_product_image_display`: Verify images display correctly
- ✓ `test_out_of_stock_indicator`: Check out-of-stock indicators

### 3. **test_cart_operations.py**
Tests for shopping cart operations:
- ✓ `test_add_to_cart_single_item`: Add one item to cart
- ⚠ **BUG #3** `test_add_to_cart_rapid_clicks_creates_duplicates`: Click 5 times rapidly creates duplicates
- ⚠ **BUG #4** `test_negative_quantity_accepted`: Set quantity to -5 via input manipulation
- ⚠ **BUG #5** `test_cart_total_calculation_mismatch`: Rounding errors with qty > 10
- ✓ `test_update_cart_quantity`: Update item quantity
- ✓ `test_remove_from_cart`: Remove items from cart
- ⚠ **BUG #6** `test_cart_session_expires`: Cart expires after 100+ seconds (slow test)
- ✓ `test_add_multiple_different_products`: Add multiple products

### 4. **test_checkout_flow.py**
Tests for checkout process:
- ✓ `test_checkout_with_valid_data`: Complete checkout successfully
- ⚠ **BUG #7** `test_checkout_accepts_invalid_email`: Accepts "notanemail" as valid email
- ⚠ **BUG #8** `test_double_submit_creates_duplicate_orders`: Click submit twice creates duplicates
- ⚠ **BUG #11** `test_tax_calculation_error`: Tax is 80% instead of 8%
- ⚠ **BUG #10** `test_payment_failure_creates_order_anyway`: Orders created on payment failure
- ✓ `test_empty_cart_checkout_prevented`: Can't checkout with empty cart
- ✓ `test_checkout_form_validation`: Form validates required fields

### 5. **test_inventory_bugs.py**
Tests for inventory management:
- ⚠ **BUG #9** `test_race_condition_overselling`: Two parallel browsers buying last item
- ✓ `test_out_of_stock_item_cannot_be_purchased`: Can't buy out-of-stock items
- ✓ `test_stock_quantity_decreases_after_purchase`: Stock decrements correctly
- ✓ `test_cannot_add_more_than_available_stock`: Can't order more than stock
- ✓ `test_stock_displayed_on_product_page`: Stock info displayed

### 6. **test_race_conditions.py**
Tests for concurrency and race conditions:
- ✓ `test_concurrent_cart_operations`: Concurrent cart modifications
- ✓ `test_concurrent_checkouts`: Multiple simultaneous checkouts
- ⚠ **BUG #12** `test_order_number_collision`: Orders around midnight/concurrent creation
- ⚠ **BUG #12** `test_order_number_collision_midnight`: Date boundary issues
- ✓ `test_rapid_add_to_cart_same_product`: Rapid clicking behavior
- ✓ `test_session_isolation`: Separate sessions maintain isolation

## Setup

### 1. Install Dependencies

```bash
cd C:\Users\jacos\ecommerce-demo\tests
pip install -r requirements-test.txt
```

### 2. Install Playwright Browsers

```bash
playwright install chromium
```

### 3. Start the Application

The tests expect the application to be running at http://localhost:5000

```bash
cd C:\Users\jacos\ecommerce-demo
python run.py
```

## Running Tests

### Run All Tests

```bash
cd C:\Users\jacos\ecommerce-demo\tests
pytest --headed
```

### Run Specific Test File

```bash
pytest test_product_browsing.py --headed
pytest test_cart_operations.py --headed
pytest test_checkout_flow.py --headed
pytest test_inventory_bugs.py --headed
pytest test_race_conditions.py --headed
```

### Run Specific Test

```bash
pytest test_cart_operations.py::test_add_to_cart_rapid_clicks_creates_duplicates --headed
```

### Run Tests by Marker

```bash
# Run only bug tests
pytest -m bug --headed

# Run only race condition tests
pytest -m race_condition --headed

# Skip slow tests
pytest -m "not slow" --headed
```

### Run in Headless Mode (CI/CD)

```bash
pytest  # Runs in headless mode by default (change in conftest.py)
```

### Run Tests in Parallel

```bash
pytest -n auto  # Uses pytest-xdist to run tests in parallel
```

## Test Output

### Verbose Output

```bash
pytest -v --headed
```

### Generate HTML Report

```bash
pytest --html=report.html --self-contained-html
```

### Coverage Report

```bash
pytest --cov=app --cov-report=html
```

## Known Bugs Tested

| Bug # | Description | Test File | Test Function |
|-------|-------------|-----------|---------------|
| #1 | XSS vulnerability in search | test_product_browsing.py | test_search_xss_vulnerability |
| #2 | Price decimal inconsistency | test_product_browsing.py | test_price_display_inconsistency |
| #3 | Rapid clicks create duplicates | test_cart_operations.py | test_add_to_cart_rapid_clicks_creates_duplicates |
| #4 | Negative quantity accepted | test_cart_operations.py | test_negative_quantity_accepted |
| #5 | Cart calculation errors | test_cart_operations.py | test_cart_total_calculation_mismatch |
| #6 | Cart session expires | test_cart_operations.py | test_cart_session_expires |
| #7 | Invalid email accepted | test_checkout_flow.py | test_checkout_accepts_invalid_email |
| #8 | Double-submit duplicates | test_checkout_flow.py | test_double_submit_creates_duplicate_orders |
| #9 | Race condition overselling | test_inventory_bugs.py | test_race_condition_overselling |
| #10 | Order created on payment fail | test_checkout_flow.py | test_payment_failure_creates_order_anyway |
| #11 | Tax is 80% not 8% | test_checkout_flow.py | test_tax_calculation_error |
| #12 | Order number collision | test_race_conditions.py | test_order_number_collision |
| #13 | Plain text passwords | (Not tested - security issue in code) |

## Test Organization

Tests are organized using pytest markers:
- `@pytest.mark.bug`: Tests that verify specific bugs
- `@pytest.mark.slow`: Tests that take longer to run (>30 seconds)
- `@pytest.mark.race_condition`: Tests that check for race conditions
- `@pytest.mark.asyncio`: Async tests (all Playwright tests)

## Writing New Tests

### Basic Test Structure

```python
import pytest
from playwright.async_api import Page, expect

@pytest.mark.asyncio
async def test_example(page: Page, base_url: str, fresh_database):
    """
    Test description here.

    Verifies:
    - Point 1
    - Point 2
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Your test code here

    # Assertions
    assert something, "Error message"
```

### Bug Test Structure

```python
@pytest.mark.asyncio
@pytest.mark.bug
async def test_bug_name(page: Page, base_url: str, fresh_database):
    """
    BUG #X: Description of the bug.

    Expected behavior: What should happen
    Actual behavior: What actually happens
    """
    # Test code that reproduces the bug

    if bug_detected:
        print("⚠ BUG #X CONFIRMED: Description")
        assert bug_condition, "Bug not detected"
```

## Best Practices

1. **Always use `fresh_database` fixture** to ensure test isolation
2. **Wait for page loads** with `await page.wait_for_load_state('networkidle')`
3. **Add timeouts** for async operations: `await page.wait_for_timeout(500)`
4. **Use descriptive assertions** with clear error messages
5. **Print test progress** to make debugging easier
6. **Test both positive and negative cases**
7. **Use locators carefully** - prefer data-testid when available

## Troubleshooting

### Tests Fail to Connect

- Ensure the application is running at http://localhost:5000
- Check if port 5000 is available
- Verify Flask app is properly started

### Browser Doesn't Launch

- Run `playwright install chromium`
- Check if Playwright is installed: `playwright --version`

### Database Issues

- The `fresh_database` fixture resets the DB before each test
- Check if database.sqlite is accessible
- Verify database seeding works: Check app/database.py

### Race Condition Tests Inconsistent

- Race condition tests may pass/fail depending on timing
- Run multiple times to verify: `pytest test_race_conditions.py -v --count=5`
- Adjust sleep times in conftest.py if needed

### Slow Tests Timeout

- Increase timeout in conftest.py browser fixture
- Run slow tests separately: `pytest -m slow --headed`

## CI/CD Integration

To run tests in CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run Playwright Tests
  run: |
    pip install -r tests/requirements-test.txt
    playwright install chromium
    pytest tests/ --html=report.html
```

Make sure to set `headless=True` in conftest.py for CI/CD environments.

## Contributing

When adding new tests:
1. Follow the existing naming conventions
2. Add appropriate markers (`@pytest.mark.bug`, etc.)
3. Include docstrings explaining what the test does
4. Update this README with new test information
5. Ensure tests are idempotent (can run multiple times)

## Support

For issues or questions about the tests:
- Check test output for detailed error messages
- Review the test docstrings for expected behavior
- Verify the application is in the expected state
- Check if the bug has been fixed (tests may need updating)
