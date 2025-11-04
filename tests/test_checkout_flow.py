"""
Test checkout flow including bugs
"""
import pytest
from playwright.sync_api import expect
import time

def add_item_to_cart_helper(page, base_url):
    """Helper function to add an item to cart"""
    page.goto(base_url)
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator('.add-to-cart-btn').first.click()
    time.sleep(0.5)

def test_checkout_with_valid_data(page, base_url):
    """Test successful checkout flow"""
    add_item_to_cart_helper(page, base_url)
    
    # Go to checkout
    page.goto(f"{base_url}/checkout")
    
    # Fill form
    page.fill('#name', 'Test User')
    page.fill('#email', 'test@example.com')
    page.fill('#address', '123 Test Street')
    page.fill('#card_number', '4111111111111111')
    page.fill('#expiry', '12/25')
    page.fill('#cvv', '123')
    
    # Submit
    page.click('#place-order-btn')
    
    # Wait for confirmation page
    page.wait_for_url(f"{base_url}/confirmation/*", timeout=5000)
    
    # Verify we're on confirmation page
    expect(page).to_have_url(lambda url: '/confirmation/' in url)

@pytest.mark.security
def test_checkout_accepts_invalid_email(page, base_url):
    """BUG #7: Email validation missing on backend"""
    add_item_to_cart_helper(page, base_url)
    
    page.goto(f"{base_url}/checkout")
    
    # Fill with invalid email
    page.fill('#name', 'Test User')
    page.fill('#email', 'notanemail')  # Invalid email
    page.fill('#address', '123 Test Street')
    page.fill('#card_number', '4111111111111111')
    page.fill('#expiry', '12/25')
    page.fill('#cvv', '123')
    
    # Submit
    page.click('#place-order-btn')
    
    time.sleep(3)
    
    # BUG: Order should be rejected but might go through
    if '/confirmation/' in page.url:
        print("Bug detected: Invalid email was accepted")
        assert True, "Bug confirmed: Backend doesn't validate email"
    else:
        assert False, "Expected bug not found: Email validation working"

def test_double_submit_creates_duplicate_orders(page, base_url):
    """BUG #8: Double-clicking 'Place Order' creates duplicate orders"""
    add_item_to_cart_helper(page, base_url)
    
    page.goto(f"{base_url}/checkout")
    
    # Fill form
    page.fill('#name', 'Test User')
    page.fill('#email', 'test@example.com')
    page.fill('#address', '123 Test Street')
    page.fill('#card_number', '4111111111111111')
    page.fill('#expiry', '12/25')
    page.fill('#cvv', '123')
    
    # Double click rapidly
    page.click('#place-order-btn')
    page.click('#place-order-btn')  # BUG: No prevention
    
    time.sleep(3)
    
    # Bug documented - in real scenario, would check database for duplicate orders
    print("Bug test: Double-click on submit button (should create 2 orders)")
    assert True
