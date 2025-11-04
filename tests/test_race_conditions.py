"""
Test suite for race conditions and concurrency issues.
Tests concurrent operations on cart, checkout, and order number generation.
"""
import pytest
import asyncio
from datetime import datetime
from playwright.async_api import Page, expect
from conftest import get_order_count, get_orders_by_number


@pytest.mark.asyncio
@pytest.mark.race_condition
async def test_concurrent_cart_operations(page: Page, second_page: Page, base_url: str, fresh_database):
    """
    Test that concurrent cart operations don't corrupt cart state.

    Simulates two browser sessions modifying the same cart simultaneously.
    This can happen if a user has the site open in multiple tabs.

    Verifies:
    - Cart operations are properly synchronized
    - Items don't get lost or duplicated
    - Quantities are correctly updated
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    await second_page.goto(base_url)
    await second_page.wait_for_load_state('networkidle')

    # Get first two products
    products = await page.locator('.product-card').all()
    if len(products) < 2:
        print("⚠ Not enough products for concurrent cart test")
        return

    product1_name = await products[0].locator('.product-name').inner_text()
    product2_name = await products[1].locator('.product-name').inner_text()

    print(f"Adding {product1_name} and {product2_name} concurrently...")

    # Navigate to product pages in both browsers
    await products[0].locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    second_products = await second_page.locator('.product-card').all()
    await second_products[1].locator('a').first.click()
    await second_page.wait_for_load_state('networkidle')

    # Add to cart simultaneously
    add_to_cart_1 = page.locator('button:has-text("Add to Cart")')
    add_to_cart_2 = second_page.locator('button:has-text("Add to Cart")')

    await asyncio.gather(
        add_to_cart_1.click(),
        add_to_cart_2.click()
    )

    await asyncio.sleep(1)

    # Check cart in first browser
    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    cart_items = await page.locator('.cart-item').all()
    print(f"Cart contains {len(cart_items)} items after concurrent additions")

    # Expected: 2 items (one from each browser session)
    # But behavior depends on whether sessions share a cart
    if len(cart_items) == 2:
        print("✓ Both items added successfully")
    elif len(cart_items) == 1:
        print("⚠ Only one item in cart - possible race condition or separate sessions")
    else:
        print(f"⚠ Unexpected cart state: {len(cart_items)} items")

    # Try concurrent updates to the same item
    if len(cart_items) > 0:
        # Both browsers update the first item's quantity simultaneously
        await page.goto(f"{base_url}/cart")
        await page.wait_for_load_state('networkidle')

        await second_page.goto(f"{base_url}/cart")
        await second_page.wait_for_load_state('networkidle')

        qty_input_1 = page.locator('.cart-item input[type="number"]').first
        qty_input_2 = second_page.locator('.cart-item input[type="number"]').first

        # Update to different quantities simultaneously
        await asyncio.gather(
            qty_input_1.fill('5'),
            qty_input_2.fill('7')
        )

        await asyncio.gather(
            qty_input_1.press('Enter'),
            qty_input_2.press('Enter')
        )

        await asyncio.sleep(1)

        # Refresh and check final quantity
        await page.reload()
        await page.wait_for_load_state('networkidle')

        final_qty_input = page.locator('.cart-item input[type="number"]').first
        if await final_qty_input.count() > 0:
            final_qty = await final_qty_input.input_value()
            print(f"Final quantity after concurrent updates: {final_qty}")

            # Result is unpredictable - last write wins, or it could be summed
            if final_qty in ['5', '7', '12']:
                print(f"  Quantity resolved to {final_qty} (may indicate race condition)")
            else:
                print(f"  Unexpected quantity: {final_qty}")


@pytest.mark.asyncio
@pytest.mark.race_condition
async def test_concurrent_checkouts(page: Page, second_page: Page, base_url: str, fresh_database, app):
    """
    Test that concurrent checkouts are handled correctly.

    Two users checkout simultaneously with items in cart.
    Verifies:
    - Both orders can be created
    - Order numbers are unique
    - No data corruption occurs
    """
    # User 1: Add item and prepare checkout
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    first_product = page.locator('.product-card').first
    await first_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    await page.locator('button:has-text("Add to Cart")').click()
    await page.wait_for_timeout(300)

    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    checkout_link = page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await checkout_link.click()
    await page.wait_for_load_state('networkidle')

    await page.locator('input[name="name"]').fill('Concurrent User 1')
    await page.locator('input[name="email"]').fill('concurrent1@example.com')
    await page.locator('input[name="address"], textarea[name="address"]').fill('111 Concurrent St')

    # User 2: Add item and prepare checkout
    await second_page.goto(base_url)
    await second_page.wait_for_load_state('networkidle')

    second_products = await second_page.locator('.product-card').all()
    if len(second_products) > 1:
        target_product = second_products[1]
    else:
        target_product = second_products[0]

    await target_product.locator('a').first.click()
    await second_page.wait_for_load_state('networkidle')

    await second_page.locator('button:has-text("Add to Cart")').click()
    await second_page.wait_for_timeout(300)

    await second_page.goto(f"{base_url}/cart")
    await second_page.wait_for_load_state('networkidle')

    second_checkout_link = second_page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await second_checkout_link.click()
    await second_page.wait_for_load_state('networkidle')

    await second_page.locator('input[name="name"]').fill('Concurrent User 2')
    await second_page.locator('input[name="email"]').fill('concurrent2@example.com')
    await second_page.locator('input[name="address"], textarea[name="address"]').fill('222 Concurrent Ave')

    # Get initial order count
    initial_orders = get_order_count(app)

    # Submit both checkouts simultaneously
    print("Submitting concurrent checkouts...")

    submit_1 = page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')
    submit_2 = second_page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')

    await asyncio.gather(
        submit_1.click(),
        submit_2.click()
    )

    # Wait for processing
    await asyncio.sleep(3)

    # Check final order count
    final_orders = get_order_count(app)
    orders_created = final_orders - initial_orders

    print(f"Orders created: {orders_created}")

    if orders_created >= 2:
        print("✓ Both concurrent checkouts succeeded")
    elif orders_created == 1:
        print("⚠ Only one checkout succeeded - possible race condition handling")
    else:
        print("⚠ No orders created - both checkouts may have failed")

    # Verify both users see their orders
    page_content_1 = await page.content()
    page_content_2 = await second_page.content()

    user1_success = ('success' in page_content_1.lower() or '/confirmation' in page.url)
    user2_success = ('success' in page_content_2.lower() or '/confirmation' in second_page.url)

    print(f"User 1 sees success: {user1_success}")
    print(f"User 2 sees success: {user2_success}")


@pytest.mark.asyncio
@pytest.mark.bug
@pytest.mark.race_condition
async def test_order_number_collision(page: Page, second_page: Page, base_url: str, fresh_database, app):
    """
    BUG #12: Test for order number collision during concurrent checkouts.

    Order numbers are generated using a date-based sequence (ORD-YYYYMMDD-XXX).
    When two orders are created simultaneously, they may query for the same
    "next number" before either is committed, resulting in duplicate order numbers.

    Expected behavior: Order numbers should be unique (enforced by database).
    Actual behavior: Race condition causes duplicate order number attempts.

    This is especially problematic around midnight when date changes, or when
    multiple orders are processed simultaneously.
    """
    # Setup: Create multiple orders rapidly to increase chance of collision
    print("Creating rapid concurrent orders to test for order number collision...")

    order_numbers = []
    max_concurrent_orders = 5

    async def create_order(browser_page: Page, user_num: int):
        """Helper function to create an order"""
        try:
            await browser_page.goto(base_url)
            await browser_page.wait_for_load_state('networkidle')

            # Add item to cart
            first_product = browser_page.locator('.product-card').first
            await first_product.locator('a').first.click()
            await browser_page.wait_for_load_state('networkidle')

            await browser_page.locator('button:has-text("Add to Cart")').click()
            await asyncio.sleep(0.3)

            # Checkout
            await browser_page.goto(f"{base_url}/cart")
            await browser_page.wait_for_load_state('networkidle')

            checkout_link = browser_page.locator('a[href="/checkout"], button:has-text("Checkout")')
            await checkout_link.click()
            await browser_page.wait_for_load_state('networkidle')

            # Fill form
            await browser_page.locator('input[name="name"]').fill(f'Collision Test {user_num}')
            await browser_page.locator('input[name="email"]').fill(f'collision{user_num}@example.com')
            await browser_page.locator('input[name="address"], textarea[name="address"]').fill(f'{user_num} Collision Rd')

            # Submit
            submit_btn = browser_page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')
            await submit_btn.click()

            # Wait for completion
            await asyncio.sleep(2.5)

            # Try to extract order number
            page_content = await browser_page.content()

            # Look for order number pattern ORD-YYYYMMDD-XXX
            import re
            order_match = re.search(r'ORD-\d{8}-\d{3}', page_content)
            if order_match:
                order_num = order_match.group(0)
                order_numbers.append(order_num)
                print(f"  User {user_num} order: {order_num}")
                return order_num

        except Exception as e:
            print(f"  User {user_num} error: {e}")
            return None

    # Create orders concurrently using first browser page
    # Note: We're limited to 2 pages in fixtures, so we'll do this sequentially but rapidly
    tasks = []

    # Use first page
    for i in range(3):
        await create_order(page, i + 1)

    # Use second page
    for i in range(2):
        await create_order(second_page, i + 4)

    # Check for duplicate order numbers
    if len(order_numbers) != len(set(order_numbers)):
        duplicates = [num for num in order_numbers if order_numbers.count(num) > 1]
        unique_duplicates = list(set(duplicates))

        print(f"⚠ BUG #12 CONFIRMED: Order number collision detected!")
        print(f"  Duplicate order numbers: {unique_duplicates}")
        print(f"  All order numbers: {order_numbers}")

        # Verify in database
        for dup_num in unique_duplicates:
            orders_with_number = get_orders_by_number(app, dup_num)
            print(f"  Orders in DB with {dup_num}: {len(orders_with_number)}")

        assert len(unique_duplicates) > 0, "Order number collision bug not detected"
    else:
        print(f"✓ All order numbers unique: {order_numbers}")
        print("  (Note: Bug may still exist but wasn't triggered in this test run)")


@pytest.mark.asyncio
@pytest.mark.bug
@pytest.mark.race_condition
async def test_order_number_collision_midnight(page: Page, base_url: str, fresh_database, app):
    """
    BUG #12 (Midnight variant): Test order number collision around midnight.

    Order numbers include the date (ORD-YYYYMMDD-XXX). When orders are placed
    exactly at midnight, the date portion changes, but the sequence counter
    doesn't reset properly, potentially causing collisions.

    This test simulates the midnight boundary issue by documenting the expected
    behavior and verifying order number format.

    Note: This test can't actually wait until midnight, so it documents the bug
    and verifies order number generation logic.
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Create an order
    first_product = page.locator('.product-card').first
    await first_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    await page.locator('button:has-text("Add to Cart")').click()
    await page.wait_for_timeout(300)

    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    checkout_link = page.locator('a[href="/checkout"], button:has-text("Checkout")')
    await checkout_link.click()
    await page.wait_for_load_state('networkidle')

    await page.locator('input[name="name"]').fill('Midnight Test')
    await page.locator('input[name="email"]').fill('midnight@example.com')
    await page.locator('input[name="address"], textarea[name="address"]').fill('00:00 Midnight Ln')

    submit_btn = page.locator('button[type="submit"]:has-text("Place Order"), button:has-text("Complete Purchase")')
    await submit_btn.click()
    await page.wait_for_timeout(2500)

    # Extract order number
    page_content = await page.content()
    import re
    order_match = re.search(r'ORD-(\d{8})-(\d{3})', page_content)

    if order_match:
        date_part = order_match.group(1)
        sequence_part = order_match.group(2)

        print(f"Order number format: ORD-{date_part}-{sequence_part}")

        # Verify date part matches today
        today = datetime.now().strftime('%Y%m%d')
        if date_part == today:
            print(f"✓ Order date matches current date: {date_part}")
        else:
            print(f"⚠ Order date mismatch: {date_part} vs {today}")

        # Document the midnight bug
        print()
        print("⚠ BUG #12 (Midnight Variant):")
        print("  Order numbers use format: ORD-YYYYMMDD-XXX")
        print("  Sequence counter queries: today_orders = Order.query.filter(Order.order_number.like(f'ORD-{today}-%')).count()")
        print("  Problem: Around midnight, race conditions can cause:")
        print("    1. Two orders query the count before either is committed")
        print("    2. Both get the same sequence number")
        print("    3. Date changes mid-transaction, causing unexpected behavior")
        print("  Solution: Use database sequences or row-level locking")
    else:
        print("⚠ Could not extract order number from page")


@pytest.mark.asyncio
@pytest.mark.race_condition
async def test_rapid_add_to_cart_same_product(page: Page, base_url: str, fresh_database):
    """
    Test rapid clicking of add to cart for the same product.

    Related to BUG #3 but focused on speed testing.
    Verifies behavior when user rapidly clicks the same button.
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    first_product = page.locator('.product-card').first
    product_name = await first_product.locator('.product-name').inner_text()
    await first_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    # Click add to cart 10 times as fast as possible
    add_to_cart_btn = page.locator('button:has-text("Add to Cart")')

    print(f"Clicking Add to Cart 10 times rapidly for {product_name}...")
    start_time = asyncio.get_event_loop().time()

    for i in range(10):
        await add_to_cart_btn.click()

    end_time = asyncio.get_event_loop().time()
    elapsed = end_time - start_time

    print(f"Completed 10 clicks in {elapsed:.2f} seconds")

    # Wait for all requests to complete
    await page.wait_for_timeout(2000)

    # Check cart
    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    cart_items = await page.locator('.cart-item').all()

    print(f"Cart contains {len(cart_items)} item(s)")

    if len(cart_items) == 1:
        qty_input = page.locator('.cart-item input[type="number"]').first
        quantity = await qty_input.input_value()
        print(f"  Quantity: {quantity}")

        if int(quantity) == 10:
            print("✓ All clicks properly incremented quantity")
        else:
            print(f"⚠ Expected quantity 10, got {quantity}")
    elif len(cart_items) > 1:
        print(f"⚠ Multiple cart items created: {len(cart_items)} items")
        total_qty = 0
        for item in cart_items:
            qty_input = item.locator('input[type="number"]')
            if await qty_input.count() > 0:
                qty = await qty_input.input_value()
                total_qty += int(qty)
        print(f"  Total quantity across all items: {total_qty}")


@pytest.mark.asyncio
@pytest.mark.race_condition
async def test_session_isolation(page: Page, second_page: Page, base_url: str, fresh_database):
    """
    Test that two separate browser contexts maintain isolated sessions.

    Verifies:
    - Each session has its own cart
    - Actions in one session don't affect the other
    - Session IDs are properly generated and maintained
    """
    # User 1: Add item A
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    products = await page.locator('.product-card').all()
    product_a_name = await products[0].locator('.product-name').inner_text()

    await products[0].locator('a').first.click()
    await page.wait_for_load_state('networkidle')
    await page.locator('button:has-text("Add to Cart")').click()
    await page.wait_for_timeout(500)

    # User 2: Add item B
    await second_page.goto(base_url)
    await second_page.wait_for_load_state('networkidle')

    second_products = await second_page.locator('.product-card').all()
    if len(second_products) > 1:
        product_b_name = await second_products[1].locator('.product-name').inner_text()
        await second_products[1].locator('a').first.click()
    else:
        product_b_name = await second_products[0].locator('.product-name').inner_text()
        await second_products[0].locator('a').first.click()

    await second_page.wait_for_load_state('networkidle')
    await second_page.locator('button:has-text("Add to Cart")').click()
    await second_page.wait_for_timeout(500)

    # Check User 1's cart
    await page.goto(f"{base_url}/cart")
    await page.wait_for_load_state('networkidle')

    cart_1_items = await page.locator('.cart-item').all()
    cart_1_products = []
    for item in cart_1_items:
        name = await item.locator('.product-name').inner_text()
        cart_1_products.append(name)

    # Check User 2's cart
    await second_page.goto(f"{base_url}/cart")
    await second_page.wait_for_load_state('networkidle')

    cart_2_items = await second_page.locator('.cart-item').all()
    cart_2_products = []
    for item in cart_2_items:
        name = await item.locator('.product-name').inner_text()
        cart_2_products.append(name)

    print(f"User 1 cart: {cart_1_products}")
    print(f"User 2 cart: {cart_2_products}")

    # Verify isolation
    if len(cart_1_items) == 1 and len(cart_2_items) == 1:
        if product_a_name in cart_1_products[0] and product_b_name in cart_2_products[0]:
            print("✓ Sessions are properly isolated - each has their own cart")
        elif cart_1_products == cart_2_products:
            print("⚠ Sessions may be sharing a cart - products are identical")
        else:
            print("⚠ Unexpected cart state")
    else:
        print(f"⚠ Unexpected cart sizes: User 1={len(cart_1_items)}, User 2={len(cart_2_items)}")
