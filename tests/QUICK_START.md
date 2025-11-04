# Quick Start Guide - E-Commerce Tests

## Setup (One-time)

```bash
# 1. Install test dependencies
cd C:\Users\jacos\ecommerce-demo\tests
pip install -r requirements-test.txt

# 2. Install Playwright browsers
playwright install chromium
```

## Running Tests

```bash
# 1. Start the application (in separate terminal)
cd C:\Users\jacos\ecommerce-demo
python run.py

# 2. Run all tests with visible browser
cd tests
pytest --headed

# 3. Or run specific test file
pytest test_cart_operations.py --headed

# 4. Or run specific bug test
pytest test_cart_operations.py::test_add_to_cart_rapid_clicks_creates_duplicates --headed
```

## Quick Commands

```bash
# Run all tests
pytest --headed

# Run only bug tests
pytest -m bug --headed

# Run without slow tests
pytest -m "not slow" --headed

# Run with HTML report
pytest --headed --html=report.html

# Run specific file
pytest test_product_browsing.py --headed
pytest test_cart_operations.py --headed
pytest test_checkout_flow.py --headed
pytest test_inventory_bugs.py --headed
pytest test_race_conditions.py --headed
```

## Test Files Overview

| File | Tests | Key Bugs |
|------|-------|----------|
| test_product_browsing.py | 8 tests | #1 XSS, #2 Price decimals |
| test_cart_operations.py | 8 tests | #3 Duplicates, #4 Negative qty, #5 Calculation, #6 Session |
| test_checkout_flow.py | 7 tests | #7 Invalid email, #8 Double-submit, #10 Payment fail, #11 Tax |
| test_inventory_bugs.py | 5 tests | #9 Race condition overselling |
| test_race_conditions.py | 6 tests | #12 Order number collision |

## Bug Tests Quick Reference

```bash
# BUG #1 - XSS in search
pytest test_product_browsing.py::test_search_xss_vulnerability --headed

# BUG #2 - Price decimals
pytest test_product_browsing.py::test_price_display_inconsistency --headed

# BUG #3 - Rapid click duplicates
pytest test_cart_operations.py::test_add_to_cart_rapid_clicks_creates_duplicates --headed

# BUG #4 - Negative quantity
pytest test_cart_operations.py::test_negative_quantity_accepted --headed

# BUG #5 - Cart calculation
pytest test_cart_operations.py::test_cart_total_calculation_mismatch --headed

# BUG #6 - Session expires (SLOW - 110 seconds)
pytest test_cart_operations.py::test_cart_session_expires --headed

# BUG #7 - Invalid email
pytest test_checkout_flow.py::test_checkout_accepts_invalid_email --headed

# BUG #8 - Double submit
pytest test_checkout_flow.py::test_double_submit_creates_duplicate_orders --headed

# BUG #9 - Overselling race condition
pytest test_inventory_bugs.py::test_race_condition_overselling --headed

# BUG #10 - Payment failure
pytest test_checkout_flow.py::test_payment_failure_creates_order_anyway --headed

# BUG #11 - Tax calculation
pytest test_checkout_flow.py::test_tax_calculation_error --headed

# BUG #12 - Order number collision
pytest test_race_conditions.py::test_order_number_collision --headed
```

## Troubleshooting

### "Connection refused" error
→ Make sure the app is running: `python run.py`

### "No module named playwright"
→ Install dependencies: `pip install -r requirements-test.txt`

### "Executable doesn't exist"
→ Install browser: `playwright install chromium`

### Tests fail randomly
→ Race condition tests may be timing-sensitive, run multiple times

### Database errors
→ Delete `test_ecommerce.db` and `database.sqlite`, restart app

## Expected Results

- **Total tests**: ~34 tests
- **Bug tests**: 12 tests (marked with ⚠)
- **Expected failures**: Most bug tests should PASS (confirming bugs exist)
- **Expected passes**: Regular functionality tests should PASS

## Tips

1. **Watch tests run**: Use `--headed` to see browser actions
2. **Speed up**: Use headless mode (remove `--headed`)
3. **Debug**: Use `--pdb` to drop into debugger on failure
4. **Verbose**: Use `-v` for detailed output
5. **Skip slow**: Use `-m "not slow"` to skip BUG #6 (110 second test)

## Next Steps

After running tests:
1. Review `report.html` for detailed results
2. Check console output for bug confirmations (⚠ markers)
3. Fix bugs and re-run tests to verify fixes
4. Add new tests for any discovered bugs
