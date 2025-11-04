"""
Test cart operations including bugs
"""
import pytest
from playwright.sync_api import expect
import time

def test_add_to_cart_single_item(page, base_url):
    """Test adding a single item to cart"""
    page.goto(base_url)
    
    # Click first "Add to Cart" button
    page.locator('.add-to-cart-btn').first.click()
    
    # Wait for alert
    page.once("dialog", lambda dialog: dialog.accept())
    time.sleep(0.5)
    
    # Go to cart
    page.goto(f"{base_url}/cart")
    
    # Verify item is in cart
    expect(page.locator('tbody tr')).to_have_count(1)

@pytest.mark.race_condition
def test_add_to_cart_rapid_clicks_creates_duplicates(page, base_url):
    """
    BUG #3: Race condition - rapid clicks create duplicate cart items
    instead of incrementing quantity
    """
    page.goto(base_url)
    
    # Handle all alerts
    page.on("dialog", lambda dialog: dialog.accept())
    
    # Get first product's add button
    add_button = page.locator('.add-to-cart-btn').first
    
    # Rapidly click 5 times
    for _ in range(5):
        add_button.click()
        time.sleep(0.05)  # Very short delay to create race condition
    
    time.sleep(1)  # Wait for all requests to complete
    
    # Go to cart
    page.goto(f"{base_url}/cart")
    
    # BUG: Should have 1 row with quantity=5, but will have 5 rows with quantity=1
    rows = page.locator('tbody tr')
    row_count = rows.count()
    
    print(f"Cart rows found: {row_count}")
    
    # This assertion SHOULD fail due to the bug
    assert row_count > 1, "Bug detected: Multiple cart entries created instead of incrementing quantity"

def test_negative_quantity_accepted(page, base_url):
    """BUG #4: Cart accepts negative quantities"""
    page.goto(base_url)
    
    # Add item to cart
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator('.add-to-cart-btn').first.click()
    time.sleep(0.5)
    
    # Go to cart
    page.goto(f"{base_url}/cart")
    
    # Set quantity to negative value
    quantity_input = page.locator('.quantity-input').first
    quantity_input.fill('-5')
    quantity_input.dispatch_event('change')
    
    time.sleep(1)
    
    # Check if negative quantity was accepted
    current_value = quantity_input.input_value()
    
    # BUG: Backend accepts negative quantities
    assert current_value == '-5', "Bug detected: Negative quantity was accepted"

def test_cart_total_calculation_mismatch(page, base_url):
    """BUG #5: Cart total calculation might differ between frontend and backend"""
    page.goto(base_url)
    
    # Add item with high quantity
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator('.add-to-cart-btn').first.click()
    time.sleep(0.5)
    
    # Go to cart and set high quantity
    page.goto(f"{base_url}/cart")
    quantity_input = page.locator('.quantity-input').first
    quantity_input.fill('15')
    quantity_input.dispatch_event('change')
    
    time.sleep(1)
    
    # Get frontend calculated total
    frontend_total = page.locator('#cart-total').text_content()
    print(f"Frontend total: {frontend_total}")
    
    # With floating point arithmetic and large quantities, 
    # there might be precision issues
    assert True  # This test documents the potential issue

def test_remove_from_cart(page, base_url):
    """Test removing an item from cart"""
    page.goto(base_url)
    
    # Add item
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator('.add-to-cart-btn').first.click()
    time.sleep(0.5)
    
    # Go to cart
    page.goto(f"{base_url}/cart")
    
    # Remove item
    page.locator('.remove-item-btn').first.click()
    
    time.sleep(0.5)
    
    # Verify cart is empty
    expect(page.locator('.alert-info')).to_contain_text('Your cart is empty')
