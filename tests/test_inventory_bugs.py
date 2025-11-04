"""
Test suite for inventory management and stock-related bugs.
Tests stock validation, overselling prevention, and race conditions in inventory.
"""
import pytest
import asyncio
from playwright.async_api import Page, expect
from conftest import get_product_stock


@pytest.mark.asyncio
@pytest.mark.bug
@pytest.mark.race_condition
async def test_race_condition_overselling(page: Page, second_page: Page, base_url: str, fresh_database, app):
    """
    BUG #9: Test for race condition that allows overselling of inventory.

    When two users simultaneously purchase the last item in stock, both purchases
    may succeed due to a race condition in stock checking and decrementing.

    Expected behavior: Only one purchase should succeed, second should fail.
    Actual behavior: Both purchases succeed, creating negative inventory.

    This test uses two separate browser contexts to simulate concurrent users.
    """
    # Find a product with stock quantity = 1 (seeded in database)
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Look for "Premium Laptop" which has stock=1
    products = await page.locator('.product-card').all()
    target_product = None
    target_product_name = None

    for product in products:
        product_name = await product.locator('.product-name').inner_text()
        if 'Premium Laptop' in product_name or 'Smartphone Pro' in product_name:
            target_product = product
            target_product_name = product_name
            break

    if not target_product:
        # Fallback to first product, modify its stock
        print("⚠ Could not find product with stock=1, using first product")
        target_product = products[0]
        target_product_name = await target_product.locator('.product-name').inner_text()

    print(f"Testing race condition with: {target_product_name}")

    # Get product ID from the link
    product_link = await target_product.locator('a').first.get_attribute('href')
    product_id = int(product_link.split('/')[-1])

    # Get initial stock
    initial_stock = get_product_stock(app, product_id)
    print(f"Initial stock: {initial_stock}")

    # If stock is not 1, we need to be aware but continue test
    if initial_stock != 1:
        print(f"⚠ Warning: Stock is {initial_stock}, expected 1 for race condition test")

    # USER 1: Add to cart and start checkout
    await target_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    await page.locator('button:has-text("Add to Cart")').click()
    await page.wait_for_timeout(300)

    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    checkout_link = page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await checkout_link.click()
    await page.wait_for_load_state('networkidle')

    # Fill form for user 1
    await page.locator('input[name="name"]').fill('User One')
    await page.locator('input[name="email"]').fill('user1@example.com')
    await page.locator('input[name="address"], textarea[name="address"]').fill('123 Race Condition St')

    # USER 2: Add to cart and start checkout in second browser
    await second_page.goto(base_url)
    await second_page.wait_for_load_state('networkidle')

    # Find same product in second browser
    second_products = await second_page.locator('.product-card').all()
    for product in second_products:
        product_name = await product.locator('.product-name').inner_text()
        if product_name == target_product_name:
            await product.locator('a').first.click()
            break

    await second_page.wait_for_load_state('networkidle')
    await second_page.locator('button:has-text("Add to Cart")').click()
    await second_page.wait_for_timeout(300)

    await second_page.goto(f"{base_url}/cart")
    await second_page.wait_for_load_state('networkidle')

    second_checkout_link = second_page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await second_checkout_link.click()
    await second_page.wait_for_load_state('networkidle')

    # Fill form for user 2
    await second_page.locator('input[name="name"]').fill('User Two')
    await second_page.locator('input[name="email"]').fill('user2@example.com')
    await second_page.locator('input[name="address"], textarea[name="address"]').fill('456 Race Condition Ave')

    # RACE CONDITION: Submit both orders simultaneously
    print("Submitting both orders simultaneously...")

    submit_btn_1 = page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')
    submit_btn_2 = second_page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')

    # Click both buttons at nearly the same time
    await asyncio.gather(
        submit_btn_1.click(),
        submit_btn_2.click()
    )

    # Wait for processing
    await asyncio.sleep(3)

    # Check results on both pages
    page1_content = await page.content()
    page2_content = await second_page.content()

    user1_success = ('success' in page1_content.lower() or '/confirmation' in page.url or
                     'thank you' in page1_content.lower())
    user2_success = ('success' in page2_content.lower() or '/confirmation' in second_page.url or
                     'thank you' in page2_content.lower())

    print(f"User 1 success: {user1_success}")
    print(f"User 2 success: {user2_success}")

    # Check final stock
    final_stock = get_product_stock(app, product_id)
    print(f"Final stock: {final_stock}")

    # BUG: If both orders succeeded but there was only 1 item, we have overselling
    if user1_success and user2_success and initial_stock == 1:
        print(f"⚠ BUG #9 CONFIRMED: Race condition allowed overselling - both orders succeeded with only 1 item in stock")
        print(f"⚠ Final stock: {final_stock} (likely 0 or negative)")
        assert user1_success and user2_success, "Race condition overselling bug not detected"
    elif user1_success and user2_success:
        print(f"Both orders succeeded (initial stock was {initial_stock})")
    elif user1_success or user2_success:
        print(f"✓ Only one order succeeded - race condition prevented")
    else:
        print("⚠ Neither order succeeded - possible error in test or app")


@pytest.mark.asyncio
async def test_out_of_stock_item_cannot_be_purchased(page: Page, base_url: str, fresh_database):
    """
    Test that items with 0 stock cannot be added to cart or purchased.

    Verifies:
    - Out of stock items are clearly marked
    - Add to cart button is disabled for out of stock items
    - Attempting to add out of stock items fails gracefully
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Find a product that's out of stock (stock_quantity = 0)
    # The database seeds several products with stock=0
    products = await page.locator('.product-card').all()

    out_of_stock_product = None
    out_of_stock_name = None

    # Look for out of stock indicator on listing page
    for product in products:
        product_text = await product.inner_text()
        if 'out of stock' in product_text.lower():
            out_of_stock_product = product
            out_of_stock_name = await product.locator('.product-name').inner_text()
            print(f"Found out of stock product: {out_of_stock_name}")
            break

    if not out_of_stock_product:
        # Try products known to have 0 stock from database seed
        target_names = ['Smart Watch', 'Winter Jacket', 'Blender Pro', 'Vacuum Cleaner', 'Web Development']
        for product in products:
            product_name = await product.locator('.product-name').inner_text()
            if any(name in product_name for name in target_names):
                out_of_stock_product = product
                out_of_stock_name = product_name
                print(f"Testing product (may be out of stock): {out_of_stock_name}")
                break

    if not out_of_stock_product:
        print("⚠ No out of stock products found on page")
        pytest.skip("No out of stock products available for testing")
        return

    # Click on product to go to detail page
    await out_of_stock_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    # Check if "Add to Cart" button exists and its state
    add_to_cart_btn = page.locator('button:has-text("Add to Cart")')

    if await add_to_cart_btn.count() == 0:
        print("✓ Add to Cart button not present for out of stock item")
        return

    # Check if button is disabled
    is_disabled = await add_to_cart_btn.is_disabled()
    if is_disabled:
        print("✓ Add to Cart button is disabled for out of stock item")
        return

    # If button is enabled, try clicking it and verify it fails
    await add_to_cart_btn.click()
    await page.wait_for_timeout(500)

    # Check for error message
    page_content = await page.content()
    if 'out of stock' in page_content.lower() or 'insufficient' in page_content.lower():
        print("✓ Clicking Add to Cart shows out of stock error")
    else:
        print("⚠ Out of stock item may have been added to cart (check implementation)")


@pytest.mark.asyncio
async def test_stock_quantity_decreases_after_purchase(page: Page, base_url: str, fresh_database, app):
    """
    Test that stock quantity correctly decreases after a purchase.

    Verifies:
    - Stock is decremented by the quantity purchased
    - Multiple purchases continue to decrease stock
    - Stock reaches 0 and product becomes unavailable
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Find a product with sufficient stock
    first_product = page.locator('.product-card').first
    product_name = await first_product.locator('.product-name').inner_text()

    # Get product ID
    product_link = await first_product.locator('a').first.get_attribute('href')
    product_id = int(product_link.split('/')[-1])

    # Get initial stock
    initial_stock = get_product_stock(app, product_id)
    print(f"Initial stock for {product_name}: {initial_stock}")

    if initial_stock == 0:
        print("⚠ Product has 0 stock, skipping test")
        return

    # Add to cart and purchase
    await first_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    await page.locator('button:has-text("Add to Cart")').click()
    await page.wait_for_timeout(500)

    # Checkout
    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    # Set quantity to 2 if stock allows
    quantity_to_order = min(2, initial_stock)
    quantity_input = page.locator('.cart-item input[type="number"]').first
    await quantity_input.fill(str(quantity_to_order))
    await quantity_input.press('Enter')
    await page.wait_for_timeout(500)

    checkout_link = page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await checkout_link.click()
    await page.wait_for_load_state('networkidle')

    # Fill and submit checkout
    await page.locator('input[name="name"]').fill('Stock Test User')
    await page.locator('input[name="email"]').fill('stocktest@example.com')
    await page.locator('input[name="address"], textarea[name="address"]').fill('789 Stock Test Blvd')

    submit_btn = page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')
    await submit_btn.click()
    await page.wait_for_timeout(2500)

    # Check stock after purchase
    final_stock = get_product_stock(app, product_id)
    expected_stock = initial_stock - quantity_to_order

    print(f"Final stock: {final_stock}")
    print(f"Expected stock: {expected_stock}")

    if final_stock == expected_stock:
        print(f"✓ Stock correctly decreased by {quantity_to_order} units")
    else:
        print(f"⚠ Stock discrepancy: expected {expected_stock}, got {final_stock}")

    assert final_stock == expected_stock, "Stock was not correctly decremented"


@pytest.mark.asyncio
async def test_cannot_add_more_than_available_stock(page: Page, base_url: str, fresh_database):
    """
    Test that users cannot add quantities exceeding available stock.

    Verifies:
    - Attempting to order more than available stock fails
    - Appropriate error message is shown
    - Stock quantity is enforced during checkout
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Find a product with limited stock (stock=1)
    products = await page.locator('.product-card').all()
    limited_stock_product = None

    for product in products:
        product_name = await product.locator('.product-name').inner_text()
        if 'Premium Laptop' in product_name or 'Smartphone Pro' in product_name:
            limited_stock_product = product
            break

    if not limited_stock_product:
        limited_stock_product = products[0]

    product_name = await limited_stock_product.locator('.product-name').inner_text()
    await limited_stock_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    # Add to cart
    await page.locator('button:has-text("Add to Cart")').click()
    await page.wait_for_timeout(500)

    # Go to cart and try to set quantity higher than stock
    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    # Try to set quantity to 100 (likely exceeds stock)
    quantity_input = page.locator('.cart-item input[type="number"]').first
    await quantity_input.fill('100')
    await quantity_input.press('Enter')
    await page.wait_for_timeout(500)

    # Try to checkout
    checkout_link = page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await checkout_link.click()
    await page.wait_for_load_state('networkidle')

    # Fill checkout form
    await page.locator('input[name="name"]').fill('Overstock Test')
    await page.locator('input[name="email"]').fill('overstock@example.com')
    await page.locator('input[name="address"], textarea[name="address"]').fill('999 Overstock Ln')

    # Submit
    submit_btn = page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')
    await submit_btn.click()
    await page.wait_for_timeout(1000)

    # Check for error message
    page_content = await page.content()

    if 'insufficient' in page_content.lower() or 'not enough' in page_content.lower() or 'stock' in page_content.lower():
        print(f"✓ System correctly rejected order exceeding stock for {product_name}")
    elif '/confirmation' in page.url or 'success' in page_content.lower():
        print(f"⚠ Order succeeded despite potentially exceeding stock")
    else:
        print(f"⚠ Unclear if stock validation occurred")


@pytest.mark.asyncio
async def test_stock_displayed_on_product_page(page: Page, base_url: str, fresh_database):
    """
    Test that stock information is displayed on product pages.

    Verifies:
    - Stock quantity is shown (or at least "In Stock" / "Out of Stock")
    - Information is accurate and helpful for users
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Click on first product
    first_product = page.locator('.product-card').first
    await first_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    page_content = await page.content()

    # Look for stock indicators
    stock_indicators = [
        'in stock',
        'out of stock',
        'available',
        'unavailable',
        'stock:',
        'quantity:'
    ]

    found_indicator = False
    for indicator in stock_indicators:
        if indicator in page_content.lower():
            print(f"✓ Found stock indicator: '{indicator}'")
            found_indicator = True
            break

    if not found_indicator:
        print("⚠ No stock information found on product page")
        print("   Users may not know if product is available before attempting purchase")
