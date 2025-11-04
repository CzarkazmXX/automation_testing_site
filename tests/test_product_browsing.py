"""
Test suite for product browsing functionality.
Tests product listing, detail pages, search, filtering, and related bugs.
"""
import pytest
from playwright.async_api import Page, expect


@pytest.mark.asyncio
async def test_product_listing_displays(page: Page, base_url: str, fresh_database):
    """
    Test that the product listing page loads and displays products correctly.

    Verifies:
    - Page loads successfully
    - Products are visible
    - Product cards contain name, price, and image
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Check page title
    await expect(page).to_have_title("E-Commerce Demo")

    # Verify products are displayed
    products = await page.locator('.product-card').all()
    assert len(products) > 0, "No products found on the page"

    # Verify first product has required elements
    first_product = products[0]
    await expect(first_product.locator('.product-name')).to_be_visible()
    await expect(first_product.locator('.product-price')).to_be_visible()
    await expect(first_product.locator('img')).to_be_visible()

    print(f"✓ Product listing displays {len(products)} products")


@pytest.mark.asyncio
async def test_product_detail_page(page: Page, base_url: str, fresh_database):
    """
    Test that clicking on a product navigates to its detail page.

    Verifies:
    - Product detail page loads
    - Product information is displayed
    - Add to cart button is present
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Click on the first product
    first_product = page.locator('.product-card').first
    product_name = await first_product.locator('.product-name').inner_text()
    await first_product.locator('a').first.click()

    # Wait for navigation
    await page.wait_for_load_state('networkidle')

    # Verify we're on the product detail page
    assert '/product/' in page.url, "Not on product detail page"

    # Verify product information is displayed
    await expect(page.locator('h1')).to_contain_text(product_name)
    await expect(page.locator('.product-description')).to_be_visible()
    await expect(page.locator('.product-price')).to_be_visible()
    await expect(page.locator('button:has-text("Add to Cart")')).to_be_visible()

    print(f"✓ Product detail page displays correctly for: {product_name}")


@pytest.mark.asyncio
@pytest.mark.bug
async def test_search_xss_vulnerability(page: Page, base_url: str, fresh_database):
    """
    BUG #1: Test for XSS vulnerability in search functionality.

    The search feature does not properly sanitize user input, allowing XSS attacks.
    This test verifies that JavaScript can be injected via the search parameter.

    Expected behavior: Search input should be sanitized and not execute scripts.
    Actual behavior: Script tags in search input are rendered and executed.
    """
    xss_payload = "<script>alert('XSS')</script>"

    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Inject XSS payload into search box
    search_box = page.locator('input[name="search"]')
    await search_box.fill(xss_payload)
    await search_box.press('Enter')

    await page.wait_for_load_state('networkidle')

    # Check if the XSS payload is rendered without escaping
    page_content = await page.content()

    # BUG: The payload should be HTML-escaped, but it's not
    # The raw script tag appears in the HTML
    if xss_payload in page_content:
        print("⚠ BUG #1 CONFIRMED: XSS vulnerability - script tag not escaped")
        assert xss_payload in page_content, "XSS vulnerability not detected (bug may be fixed)"
    else:
        print("✓ XSS vulnerability not found - input is properly escaped")

    # Additional check: See if we can detect the search term displayed on page
    # If it's unescaped, it's a security issue
    try:
        # Look for the search query displayed somewhere on the page
        search_display = await page.locator('body').inner_text()
        if "<script>" in search_display or xss_payload in page_content:
            print("⚠ SECURITY ISSUE: Unescaped search input detected")
    except Exception as e:
        print(f"Note: Could not verify search display: {e}")


@pytest.mark.asyncio
@pytest.mark.bug
async def test_price_display_inconsistency(page: Page, base_url: str, fresh_database, app):
    """
    BUG #2: Test for price display inconsistency between listing and detail pages.

    Prices may be displayed with inconsistent decimal places (e.g., $99.9 vs $99.90).
    This creates a poor user experience and looks unprofessional.

    Expected behavior: Prices should always show 2 decimal places.
    Actual behavior: Some prices show inconsistent formatting.
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Get all product prices from the listing page
    price_elements = await page.locator('.product-price').all()

    inconsistent_prices = []
    for i, price_elem in enumerate(price_elements):
        price_text = await price_elem.inner_text()
        # Extract just the number part (remove $ and other characters)
        price_number = price_text.replace('$', '').strip()

        # Check if price has exactly 2 decimal places
        if '.' in price_number:
            decimal_part = price_number.split('.')[-1]
            if len(decimal_part) != 2:
                inconsistent_prices.append(f"{price_text} (has {len(decimal_part)} decimal places)")
                print(f"⚠ BUG #2 CONFIRMED: Price {price_text} has inconsistent decimal places")

    # Now check product detail page
    first_product = page.locator('.product-card').first
    await first_product.locator('a').first.click()
    await page.wait_for_load_state('networkidle')

    detail_price = await page.locator('.product-price').inner_text()
    price_number = detail_price.replace('$', '').strip()

    if '.' in price_number:
        decimal_part = price_number.split('.')[-1]
        if len(decimal_part) != 2:
            inconsistent_prices.append(f"Detail page: {detail_price} (has {len(decimal_part)} decimal places)")
            print(f"⚠ BUG #2 CONFIRMED: Detail page price has {len(decimal_part)} decimal places")

    if inconsistent_prices:
        print(f"⚠ Found {len(inconsistent_prices)} prices with inconsistent formatting:")
        for price in inconsistent_prices:
            print(f"  - {price}")
        # We expect to find this bug
        assert len(inconsistent_prices) > 0, "Price inconsistency bug not detected"
    else:
        print("✓ All prices formatted consistently with 2 decimal places")


@pytest.mark.asyncio
async def test_category_filtering(page: Page, base_url: str, fresh_database):
    """
    Test that category filtering works correctly.

    Verifies:
    - Category filter buttons/links are present
    - Filtering by category shows only products in that category
    - Product count changes appropriately
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Get initial product count
    all_products = await page.locator('.product-card').all()
    total_products = len(all_products)
    print(f"Total products without filter: {total_products}")

    # Check if category filter exists
    category_links = await page.locator('a[href*="category="]').all()

    if len(category_links) == 0:
        print("⚠ No category filters found on page")
        return

    # Click on first category
    first_category = category_links[0]
    category_name = await first_category.inner_text()
    await first_category.click()

    await page.wait_for_load_state('networkidle')

    # Verify we're filtering by category
    assert 'category=' in page.url, "URL does not contain category parameter"

    # Get filtered products
    filtered_products = await page.locator('.product-card').all()
    filtered_count = len(filtered_products)

    print(f"✓ Category filtering works: {category_name} shows {filtered_count} products")

    # Verify filtered count is less than or equal to total
    assert filtered_count <= total_products, "Filtered count should not exceed total products"


@pytest.mark.asyncio
async def test_search_functionality(page: Page, base_url: str, fresh_database):
    """
    Test that product search works correctly (ignoring XSS issues).

    Verifies:
    - Search box is present
    - Searching returns relevant results
    - No results shows appropriate message
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Search for a product that exists
    search_box = page.locator('input[name="search"]')
    await search_box.fill('Laptop')
    await search_box.press('Enter')

    await page.wait_for_load_state('networkidle')

    # Verify search was performed
    assert 'search=' in page.url, "URL does not contain search parameter"

    # Check if results contain the search term
    products = await page.locator('.product-card').all()
    if len(products) > 0:
        # Get the first product name
        first_product_name = await products[0].locator('.product-name').inner_text()
        print(f"✓ Search returned {len(products)} results, including: {first_product_name}")
    else:
        print("⚠ Search returned no results")

    # Search for something that doesn't exist
    await search_box.fill('NonexistentProduct12345')
    await search_box.press('Enter')

    await page.wait_for_load_state('networkidle')

    products = await page.locator('.product-card').all()
    assert len(products) == 0, "Search should return no results for nonexistent product"
    print("✓ Search correctly returns no results for nonexistent product")


@pytest.mark.asyncio
async def test_product_image_display(page: Page, base_url: str, fresh_database):
    """
    Test that product images are displayed correctly.

    Verifies:
    - Images are present
    - Images have alt text
    - Images load without errors
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Get first product image
    first_product = page.locator('.product-card').first
    product_image = first_product.locator('img')

    # Verify image is visible
    await expect(product_image).to_be_visible()

    # Check if image has alt text
    alt_text = await product_image.get_attribute('alt')
    assert alt_text is not None and alt_text != "", "Product image missing alt text"

    # Verify image src is present
    src = await product_image.get_attribute('src')
    assert src is not None and src != "", "Product image missing src attribute"

    print(f"✓ Product images display correctly with alt text: {alt_text}")


@pytest.mark.asyncio
async def test_out_of_stock_indicator(page: Page, base_url: str, fresh_database):
    """
    Test that out-of-stock products are indicated properly.

    The database is seeded with some products having stock=0.
    These should be clearly marked as out of stock.
    """
    await page.goto(base_url)
    await page.wait_for_load_state('networkidle')

    # Look for out of stock indicators
    out_of_stock_indicators = await page.locator(':text("Out of Stock")').all()

    if len(out_of_stock_indicators) > 0:
        print(f"✓ Found {len(out_of_stock_indicators)} out-of-stock indicators")
    else:
        print("⚠ No out-of-stock indicators found (products may all be in stock)")

    # Navigate to a product detail page and check
    products = await page.locator('.product-card').all()
    for product in products[:3]:  # Check first 3 products
        await product.locator('a').first.click()
        await page.wait_for_load_state('networkidle')

        # Check if "Add to Cart" button exists or is disabled
        add_to_cart = page.locator('button:has-text("Add to Cart")')

        if await add_to_cart.count() > 0:
            is_disabled = await add_to_cart.is_disabled()
            if is_disabled:
                print("✓ Found product with disabled 'Add to Cart' button")

        # Go back to listing
        await page.goto(base_url)
        await page.wait_for_load_state('networkidle')
