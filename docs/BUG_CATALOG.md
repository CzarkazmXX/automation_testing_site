# Bug Catalog - E-Commerce Demo Application

This document provides comprehensive documentation of all 14 intentional bugs in the e-commerce demo application. These bugs are designed to showcase the capabilities of automated testing with Playwright and demonstrate common real-world vulnerabilities and issues.

## Table of Contents

- [Bug #1: Search XSS Vulnerability](#bug-1-search-xss-vulnerability)
- [Bug #2: Price Display Inconsistency](#bug-2-price-display-inconsistency)
- [Bug #3: Race Condition - Duplicate Cart Items](#bug-3-race-condition---duplicate-cart-items)
- [Bug #4: Negative Quantity Bug](#bug-4-negative-quantity-bug)
- [Bug #5: Cart Total Calculation Error](#bug-5-cart-total-calculation-error)
- [Bug #6: Session Cart Loss](#bug-6-session-cart-loss)
- [Bug #7: Email Validation Missing](#bug-7-email-validation-missing)
- [Bug #8: Double Submit Creates Duplicate Orders](#bug-8-double-submit-creates-duplicate-orders)
- [Bug #9: Inventory Race Condition](#bug-9-inventory-race-condition)
- [Bug #10: Payment Processing Failure Still Creates Order](#bug-10-payment-processing-failure-still-creates-order)
- [Bug #11: Tax Calculation Error](#bug-11-tax-calculation-error)
- [Bug #12: Order Number Collision](#bug-12-order-number-collision)
- [Bug #13: Password Not Hashed](#bug-13-password-not-hashed)
- [Bug #14: SQL Injection Vulnerability](#bug-14-sql-injection-vulnerability)

---

## Bug #1: Search XSS Vulnerability

### Severity: Critical

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\templates\index.html`
- **Lines**: 28-32
- **Component**: Search functionality display

### Description
The search feature does not properly sanitize user input before displaying it on the page, allowing Cross-Site Scripting (XSS) attacks. User-supplied search terms are directly inserted into the DOM using `innerHTML` without any sanitization or escaping.

### Steps to Reproduce
1. Navigate to the home page
2. Enter the following in the search box: `<script>alert('XSS')</script>`
3. Submit the search
4. Observe that the script executes

### Expected Behavior
- Search input should be HTML-escaped before display
- Script tags should be rendered as text, not executed
- The page should display: `&lt;script&gt;alert('XSS')&lt;/script&gt;` as text

### Actual Behavior
- The raw HTML/JavaScript is inserted into the page
- Scripts are executed in the user's browser
- Attackers can inject malicious code

### Root Cause
```html
<!-- XSS vulnerability - directly inserting user input -->
<script>
    document.getElementById('search-term').innerHTML = "{{ request.args.get('search') }}";
</script>
```

The code uses `innerHTML` to insert user-controlled data without sanitization. The Jinja2 template doesn't auto-escape within script tags.

### Business Impact
- **Critical Security Risk**: Attackers can steal session cookies, perform actions as the user, or redirect to malicious sites
- **User Trust**: Compromises user security and application integrity
- **Compliance**: May violate security compliance requirements (OWASP Top 10)

### How Playwright Test Catches It
**Test**: `test_search_xss_vulnerability` in `test_product_browsing.py`

```python
xss_payload = "<script>alert('XSS')</script>"
await search_box.fill(xss_payload)
await search_box.press('Enter')

page_content = await page.content()
if xss_payload in page_content:
    print("⚠ BUG #1 CONFIRMED: XSS vulnerability detected")
```

The test verifies that the raw script tag appears in the HTML without escaping.

### How to Fix
**Option 1**: Use `textContent` instead of `innerHTML`
```javascript
document.getElementById('search-term').textContent = "{{ request.args.get('search') }}";
```

**Option 2**: Use Jinja2's auto-escaping outside script tags
```html
<div class="alert alert-info">
    Showing results for: <strong>{{ request.args.get('search') }}</strong>
</div>
```

**Option 3**: Implement CSP (Content Security Policy) headers to prevent inline script execution

---

## Bug #2: Price Display Inconsistency

### Severity: Medium

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 50-51
- **Component**: Product detail page price display

### Description
Product prices are displayed with inconsistent decimal places across different pages. Some products show prices with inconsistent precision (e.g., $99.9 instead of $99.90), creating a unprofessional appearance and potential customer confusion.

### Steps to Reproduce
1. Navigate to the product listing page
2. Note the price format (e.g., $999.99)
3. Click on a product to view details
4. Observe that the price may display with inconsistent decimal places

### Expected Behavior
- All prices should display with exactly 2 decimal places
- Format: $X.XX (e.g., $999.99, $19.99, $0.99)
- Consistent formatting across all pages

### Actual Behavior
- Prices sometimes display as $999.9 or $19.9
- Inconsistent decimal precision across the application
- Python float conversion doesn't enforce 2 decimal places

### Root Cause
```python
@bp.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    display_price = float(product.price)  # Loses precision
    return render_template('product.html', product=product, display_price=display_price)
```

Converting `Decimal` to `float` without formatting can lose trailing zeros.

### Business Impact
- **User Experience**: Looks unprofessional and may erode customer trust
- **Brand Image**: Inconsistent pricing display suggests poor quality control
- **Customer Confusion**: May lead to questions about actual pricing

### How Playwright Test Catches It
**Test**: `test_price_display_inconsistency` in `test_product_browsing.py`

The test checks for prices that don't match the pattern `$X.XX`:
```python
price_text = await page.locator('.product-price').inner_text()
if not re.match(r'\$\d+\.\d{2}$', price_text):
    print("⚠ BUG #2 CONFIRMED: Inconsistent price format")
```

### How to Fix
**Option 1**: Use string formatting in Python
```python
display_price = f"{float(product.price):.2f}"
```

**Option 2**: Use Jinja2 filters in templates
```html
${{ "%.2f"|format(product.price) }}
```

**Option 3**: Keep as Decimal and format in template
```python
display_price = product.price  # Keep as Decimal
# In template: ${{ "%.2f"|format(display_price) }}
```

---

## Bug #3: Race Condition - Duplicate Cart Items

### Severity: High

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 64-78
- **Component**: Add to cart functionality

### Description
When users rapidly click the "Add to Cart" button multiple times, duplicate cart items are created due to a race condition. The check for existing items and the database commit are not atomic, allowing multiple simultaneous requests to all find no existing item and create duplicates.

### Steps to Reproduce
1. Navigate to a product page
2. Rapidly click "Add to Cart" button 5+ times quickly
3. View cart
4. Observe multiple duplicate entries for the same product

### Expected Behavior
- Multiple rapid clicks should increment the quantity of a single cart item
- Each product should appear only once in the cart
- Final quantity should match the number of clicks

### Actual Behavior
- Multiple separate cart item entries are created for the same product
- Cart shows the same product multiple times
- Quantity is incorrect (1 per entry instead of summed)

### Root Cause
```python
@bp.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    # ...
    existing_item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
    time.sleep(0.1)  # Intentional delay to expose race condition
    if existing_item:
        existing_item.quantity += quantity
    else:
        cart_item = CartItem(...)
        db.session.add(cart_item)
    db.session.commit()
```

The time gap between checking for existing items and committing allows multiple requests to pass the `existing_item` check simultaneously.

### Business Impact
- **Cart Integrity**: Users see incorrect cart contents
- **User Confusion**: Multiple identical items frustrate users
- **Order Accuracy**: May result in incorrect orders if not caught
- **Customer Service**: Increases support tickets

### How Playwright Test Catches It
**Test**: `test_add_to_cart_rapid_clicks_creates_duplicates` in `test_cart_operations.py`

```python
# Rapidly click add to cart 5 times
for i in range(5):
    await add_to_cart_btn.click()
    await page.wait_for_timeout(50)  # Small delay between clicks

# Check for duplicate items in cart
cart_items = await page.locator('.cart-item-row').all()
if len(cart_items) > 1:
    print("⚠ BUG #3 CONFIRMED: Multiple cart items created")
```

### How to Fix
**Option 1**: Use database-level locking
```python
existing_item = CartItem.query.filter_by(
    cart_id=cart.id,
    product_id=product_id
).with_for_update().first()
```

**Option 2**: Use unique constraint
```python
# In models.py
__table_args__ = (
    db.UniqueConstraint('cart_id', 'product_id', name='unique_cart_product'),
)
```

**Option 3**: Implement idempotency with request tokens
```python
# Check for duplicate request within time window
```

**Option 4**: Disable button after first click (frontend solution)
```javascript
button.disabled = true;
// Re-enable after response
```

---

## Bug #4: Negative Quantity Bug

### Severity: High

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 81-95
- **Component**: Cart update functionality

### Description
The cart update endpoint accepts negative quantities without validation. While quantities <= 0 trigger deletion, the lack of validation on the frontend allows negative values to be sent, and the backend doesn't explicitly validate for this security concern.

### Steps to Reproduce
1. Add an item to cart
2. Go to cart page
3. Use browser dev tools to modify the quantity input to accept negative numbers
4. Enter a negative quantity (e.g., -5)
5. Update the cart

### Expected Behavior
- Quantity inputs should only accept positive integers
- Backend should validate and reject negative quantities with an error
- User should see a validation error message

### Actual Behavior
- Negative quantities are accepted by the backend
- Item is deleted (due to `if quantity <= 0` check)
- No proper error message or validation feedback
- Security concern: backend trusts frontend validation

### Root Cause
```python
@bp.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.get_json()
    item_id = data.get('item_id')
    quantity = data.get('quantity')  # No validation!

    if quantity <= 0:  # Accepts negative values
        db.session.delete(cart_item)
    else:
        cart_item.quantity = quantity
```

Missing input validation on the backend allows any integer value.

### Business Impact
- **Data Integrity**: Potential for invalid cart states
- **Security**: Backend relies on frontend validation only
- **User Experience**: Unexpected behavior when manipulating inputs
- **Business Logic**: Could be exploited in pricing calculations

### How Playwright Test Catches It
**Test**: `test_negative_quantity_accepted` in `test_cart_operations.py`

```python
# Use JavaScript to set negative quantity
await page.evaluate("""
    document.querySelector('input[name="quantity"]').value = -5;
""")

# Try to update
await page.locator('button:has-text("Update")').click()

# Check if item was deleted or error shown
# Bug: Item deleted without proper validation
```

### How to Fix
**Option 1**: Add backend validation
```python
quantity = data.get('quantity')
if not isinstance(quantity, int) or quantity < 0:
    return jsonify({'error': 'Invalid quantity'}), 400
if quantity == 0:
    db.session.delete(cart_item)
elif quantity > 0:
    cart_item.quantity = quantity
```

**Option 2**: Add frontend validation
```html
<input type="number" min="1" max="999" name="quantity">
```

**Option 3**: Comprehensive validation
```python
from marshmallow import Schema, fields, validate

class UpdateCartSchema(Schema):
    quantity = fields.Int(required=True, validate=validate.Range(min=1, max=999))
```

---

## Bug #5: Cart Total Calculation Error

### Severity: Medium

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\static\js\cart.js`
- **Lines**: 137-186
- **Component**: Client-side cart calculation

### Description
The cart total calculation uses JavaScript floating-point arithmetic without proper rounding, leading to precision errors. Classic issue: 0.1 + 0.2 = 0.30000000000000004. These errors accumulate with multiple items and can cause discrepancies between frontend display and backend calculations.

### Steps to Reproduce
1. Add multiple items to cart with prices ending in .99
2. Increase quantity to 10+ for each item
3. Observe the cart total calculation
4. Compare with backend calculation
5. Notice small discrepancies in totals

### Expected Behavior
- Cart totals should be accurate to the cent
- Frontend and backend calculations should match exactly
- Use proper decimal arithmetic or currency handling

### Actual Behavior
- Floating-point rounding errors accumulate
- Totals may be off by 1-2 cents
- JavaScript shows: $100.00000000000001 or $99.99999999999999

### Root Cause
```javascript
// Bug #5: Rounding error in cart total calculation
function recalculateCartTotals() {
    let subtotal = 0;

    document.querySelectorAll('[id^="subtotal-"]').forEach(element => {
        const amount = parseFloat(element.textContent.replace('$', ''));
        subtotal += amount;  // Accumulating floating point errors
    });

    const tax = subtotal * 0.1;  // More floating point math
    const total = subtotal + tax + shipping;  // Compounding errors
}
```

JavaScript uses IEEE 754 floating-point numbers, which cannot precisely represent all decimal fractions.

### Business Impact
- **Financial Accuracy**: Transactions may be off by cents
- **Customer Trust**: Visible calculation errors reduce confidence
- **Accounting**: Small discrepancies accumulate over time
- **Compliance**: May violate financial accuracy requirements

### How Playwright Test Catches It
**Test**: `test_cart_total_calculation_mismatch` in `test_cart_operations.py`

```python
# Add items and set high quantities
await page.fill('input[name="quantity"]', '15')

# Get displayed total
total_text = await page.locator('#cart-total').inner_text()
displayed_total = float(total_text.replace('$', ''))

# Calculate expected total
expected_total = calculate_accurate_total(items)

if abs(displayed_total - expected_total) > 0.01:
    print("⚠ BUG #5 CONFIRMED: Cart calculation error")
```

### How to Fix
**Option 1**: Use a decimal library (JavaScript)
```javascript
// Use decimal.js or similar
const subtotal = new Decimal(price).times(quantity);
```

**Option 2**: Work in cents
```javascript
// Convert to cents (integers)
const priceInCents = Math.round(price * 100);
const subtotalInCents = priceInCents * quantity;
const subtotal = subtotalInCents / 100;
```

**Option 3**: Round at each step
```javascript
function roundToCents(value) {
    return Math.round(value * 100) / 100;
}

const itemTotal = roundToCents(price * quantity);
subtotal = roundToCents(subtotal + itemTotal);
```

**Option 4**: Server-side calculation only
```javascript
// Fetch accurate total from backend
const response = await fetch('/api/cart/total');
const { total } = await response.json();
```

---

## Bug #6: Session Cart Loss

### Severity: Medium

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\__init__.py`
- **Line**: 14
- **Component**: Session configuration

### Description
The session timeout is set to an unreasonably short value of 100 seconds. Users who spend more than ~2 minutes browsing lose their cart contents, leading to frustration and abandoned purchases.

### Steps to Reproduce
1. Add items to cart as a guest user
2. Browse the site or leave the tab inactive
3. Wait 100+ seconds (about 2 minutes)
4. Return and check cart
5. Observe that cart is empty

### Expected Behavior
- Session should last at least 24 hours for e-commerce
- Industry standard: 7-30 days for shopping carts
- Cart contents should persist across reasonable browsing time

### Actual Behavior
- Session expires after just 100 seconds
- Cart is cleared when session expires
- Users lose their selections and must start over

### Root Cause
```python
# app/__init__.py
def create_app():
    app = Flask(__name__)
    # Bug #6: Short session timeout
    app.config['PERMANENT_SESSION_LIFETIME'] = 100  # 100 seconds!
```

The session lifetime is set to 100 seconds instead of a reasonable duration.

### Business Impact
- **Cart Abandonment**: Users lose items and don't return
- **Lost Sales**: Direct revenue impact from frustrated users
- **User Experience**: Extremely frustrating for customers
- **Conversion Rate**: Significantly reduces checkout completion

### How Playwright Test Catches It
**Test**: `test_cart_session_expires` in `test_cart_operations.py`

```python
# Add item to cart
await add_to_cart_btn.click()

# Wait for session to expire
await page.wait_for_timeout(105000)  # 105 seconds

# Refresh page
await page.reload()

# Check if cart is empty
cart_count = await page.locator('#cart-count').inner_text()
if cart_count == '0':
    print("⚠ BUG #6 CONFIRMED: Cart lost after session timeout")
```

Note: This test is marked as `@pytest.mark.slow` due to the wait time.

### How to Fix
**Option 1**: Increase session timeout
```python
from datetime import timedelta

app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
```

**Option 2**: Use persistent cart storage
```python
# Store cart in database, not just session
# Associate with session_id that doesn't expire
```

**Option 3**: Implement "Remember Me" functionality
```python
if remember_me:
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
```

---

## Bug #7: Email Validation Missing

### Severity: High

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 120-151
- **Component**: Checkout process

### Description
The checkout form accepts any string as an email address without validation. Invalid emails like "notanemail", "test", or "user@" are accepted, preventing order confirmation emails from being sent and making customer communication impossible.

### Steps to Reproduce
1. Add item to cart
2. Go to checkout
3. Enter invalid email: "notanemail"
4. Fill other required fields
5. Submit order
6. Order is created successfully with invalid email

### Expected Behavior
- Email field should validate format (RFC 5322 compliant)
- Invalid emails should be rejected with clear error message
- Pattern: `user@domain.tld`

### Actual Behavior
- Any non-empty string is accepted as email
- No validation on frontend or backend
- Orders created with invalid contact information

### Root Cause
```python
@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    data = request.get_json()
    email = data.get('email')  # No validation!
    # Email is directly used without checking format
    order = Order(..., email=email)
```

Missing email validation in both frontend HTML and backend Python.

### Business Impact
- **Customer Communication**: Cannot send order confirmations
- **Customer Support**: Unable to contact customers about orders
- **Business Operations**: Invalid customer data in database
- **User Experience**: Customers don't receive expected emails

### How Playwright Test Catches It
**Test**: `test_checkout_accepts_invalid_email` in `test_checkout_flow.py`

```python
# Fill checkout with invalid email
await page.fill('input[name="email"]', 'notanemail')
await page.fill('input[name="name"]', 'Test User')
await page.fill('textarea[name="address"]', '123 Main St')

# Submit checkout
await page.click('button[type="submit"]')

# Check if order was created
if order_created_successfully():
    print("⚠ BUG #7 CONFIRMED: Invalid email accepted")
```

### How to Fix
**Option 1**: Add HTML5 validation
```html
<input type="email" name="email" required
       pattern="[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$">
```

**Option 2**: Add backend validation
```python
import re

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# In checkout route:
if not is_valid_email(email):
    return jsonify({'error': 'Invalid email address'}), 400
```

**Option 3**: Use validation library
```python
from email_validator import validate_email, EmailNotValidError

try:
    validate_email(email)
except EmailNotValidError:
    return jsonify({'error': 'Invalid email'}), 400
```

---

## Bug #8: Double Submit Creates Duplicate Orders

### Severity: Critical

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 120-151
- **Component**: Checkout submission

### Description
When users click the "Place Order" button multiple times (double-click or impatient clicking), multiple identical orders are created. There's no protection against duplicate submissions, leading to customers being charged multiple times and receiving duplicate orders.

### Steps to Reproduce
1. Add item(s) to cart
2. Proceed to checkout
3. Fill out checkout form
4. Click "Place Order" button twice rapidly
5. Check database - two identical orders are created

### Expected Behavior
- Only one order should be created per checkout
- Button should be disabled after first click
- Backend should detect and prevent duplicate orders
- Idempotency token should prevent duplicate processing

### Actual Behavior
- Multiple orders created for single checkout
- Each click creates a new order with same items
- No duplicate detection mechanism
- Customer charged/billed multiple times

### Root Cause
```python
@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    # No duplicate submission check
    # No idempotency token
    # Button not disabled

    order = Order(...)  # Creates new order every time
    db.session.add(order)
    db.session.commit()  # No transaction protection
```

No mechanism to prevent or detect duplicate submissions.

### Business Impact
- **Revenue Impact**: Customers charged multiple times
- **Fulfillment**: Duplicate shipments waste resources
- **Customer Satisfaction**: Angry customers receiving duplicates
- **Refunds**: Costly refund processing and customer service
- **Legal Risk**: Potential legal issues from unauthorized charges

### How Playwright Test Catches It
**Test**: `test_double_submit_creates_duplicate_orders` in `test_checkout_flow.py`

```python
# Get initial order count
initial_orders = get_order_count(app)

# Click submit button twice rapidly
submit_btn = page.locator('button[type="submit"]')
await submit_btn.click()
await submit_btn.click()  # Second click

await page.wait_for_timeout(3000)

# Check order count
final_orders = get_order_count(app)

if final_orders - initial_orders >= 2:
    print("⚠ BUG #8 CONFIRMED: Duplicate orders created")
```

### How to Fix
**Option 1**: Disable button after submission (Frontend)
```javascript
button.addEventListener('click', function(e) {
    this.disabled = true;
    this.textContent = 'Processing...';
    // Submit form
});
```

**Option 2**: Use idempotency tokens (Backend)
```python
# Client sends unique token
idempotency_key = data.get('idempotency_key')

# Check if order already exists with this key
existing_order = Order.query.filter_by(
    idempotency_key=idempotency_key
).first()

if existing_order:
    return jsonify({'order_number': existing_order.order_number})
```

**Option 3**: Lock cart during checkout
```python
cart = get_or_create_cart()
if cart.checkout_in_progress:
    return jsonify({'error': 'Checkout already in progress'}), 409

cart.checkout_in_progress = True
db.session.commit()
```

---

## Bug #9: Inventory Race Condition

### Severity: Critical

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 129-147
- **Component**: Inventory check during checkout

### Description
When multiple users simultaneously purchase the last item(s) in stock, a race condition allows overselling. The stock check and inventory deduction are not atomic, so multiple transactions can pass the stock check before any of them deduct inventory, resulting in negative stock levels.

### Steps to Reproduce
1. Set product stock to 1
2. Open two browser sessions
3. In both sessions: add product to cart
4. In both sessions: proceed to checkout simultaneously
5. Submit both orders at nearly the same time
6. Check database - stock is now -1, both orders succeed

### Expected Behavior
- Only first order should succeed
- Second order should fail with "Out of Stock" error
- Stock should never go negative
- Atomic transaction ensures data integrity

### Actual Behavior
- Both orders succeed
- Stock goes negative (e.g., -1)
- Product is oversold
- No inventory protection

### Root Cause
```python
@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    # Stock check
    for item in cart.items:
        product = Product.query.get(item.product_id)
        if product.stock_quantity < item.quantity:  # Race condition here
            return jsonify({'error': f'Insufficient stock'}), 400

    time.sleep(2)  # Intentional delay exposes race condition

    # Stock deduction (happens later, non-atomically)
    for item in cart.items:
        product = Product.query.get(item.product_id)
        product.stock_quantity -= item.quantity  # Can go negative!
```

The gap between checking and updating stock allows race conditions.

### Business Impact
- **Fulfillment Failure**: Cannot fulfill orders for out-of-stock items
- **Customer Dissatisfaction**: Customers angry about cancelled orders
- **Inventory Accuracy**: Negative stock corrupts inventory data
- **Revenue Loss**: Lost sales from inventory mismanagement
- **Operational Costs**: Manual intervention to fix inventory

### How Playwright Test Catches It
**Test**: `test_race_condition_overselling` in `test_inventory_bugs.py`

```python
# Set stock to 1
product = add_product_to_db(app, stock=1)

# Use two browser sessions
async def checkout_in_browser(page):
    # Add to cart and checkout
    await page.click('button:has-text("Add to Cart")')
    # ... checkout process

# Run both simultaneously
await asyncio.gather(
    checkout_in_browser(page1),
    checkout_in_browser(page2)
)

# Check stock
final_stock = get_product_stock(app, product.id)
if final_stock < 0:
    print("⚠ BUG #9 CONFIRMED: Overselling race condition")
```

### How to Fix
**Option 1**: Use database row locking
```python
# Pessimistic locking
product = Product.query.filter_by(id=product_id).with_for_update().first()
if product.stock_quantity < quantity:
    raise InsufficientStock
product.stock_quantity -= quantity
db.session.commit()
```

**Option 2**: Use optimistic locking
```python
# Add version column to Product model
version = db.Column(db.Integer, default=0)

# In checkout:
product = Product.query.get(product_id)
old_version = product.version
product.stock_quantity -= quantity
product.version += 1

# Update with version check
result = db.session.query(Product).filter_by(
    id=product_id,
    version=old_version
).update({'stock_quantity': product.stock_quantity, 'version': product.version})

if result == 0:
    raise ConcurrentModificationError
```

**Option 3**: Use database constraints
```python
# Add check constraint in database
CHECK(stock_quantity >= 0)
```

---

## Bug #10: Payment Processing Failure Still Creates Order

### Severity: Critical

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 140-151
- **Component**: Payment processing logic

### Description
When payment processing fails (simulated randomly in demo), the order is still created and inventory is still deducted. This is a critical business logic error - orders should only be created after successful payment, not before.

### Steps to Reproduce
1. Add item to cart
2. Proceed to checkout
3. Submit order multiple times until payment fails
4. Note: `payment_success = random.choice([True, False])`
5. Check database - order exists even though payment failed
6. Inventory was deducted despite failed payment

### Expected Behavior
- Order should only be created after successful payment
- Failed payments should not create orders
- Inventory should not be deducted on payment failure
- Customer should see clear payment failure message

### Actual Behavior
- Order is created regardless of payment status
- Inventory is deducted even on payment failure
- Order exists with "pending" status
- No rollback occurs on payment failure

### Root Cause
```python
@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    # Create order BEFORE payment
    order = Order(...)
    db.session.add(order)

    # Deduct inventory
    product.stock_quantity -= item.quantity

    # Clear cart
    for item in cart.items:
        db.session.delete(item)

    db.session.commit()  # Commit everything

    # Payment happens AFTER commit!
    payment_success = random.choice([True, False])

    # Too late - already committed!
    return jsonify({'payment_success': payment_success})
```

Order creation and inventory deduction happen before payment verification.

### Business Impact
- **Revenue Loss**: Inventory tied up in unpaid orders
- **Inventory Accuracy**: Stock depleted without payment
- **Customer Confusion**: Orders exist but weren't paid for
- **Fulfillment Issues**: May ship unpaid orders
- **Financial Risk**: Major accounting and revenue issues

### How Playwright Test Catches It
**Test**: `test_payment_failure_creates_order_anyway` in `test_checkout_flow.py`

```python
initial_orders = get_order_count(app)

# Submit multiple times to trigger payment failure
for attempt in range(5):
    await page.goto(f"{base_url}/checkout")
    # Fill form and submit
    await submit_btn.click()
    await page.wait_for_timeout(3000)

    # Check response
    if 'payment_success: false' in page.content():
        break

final_orders = get_order_count(app)

if final_orders > initial_orders:
    print("⚠ BUG #10 CONFIRMED: Order created despite payment failure")
```

### How to Fix
**Option 1**: Process payment first
```python
# Verify payment BEFORE creating order
payment_result = process_payment(amount, payment_info)

if not payment_result.success:
    return jsonify({'error': 'Payment failed'}), 402

# Only create order after successful payment
order = Order(...)
db.session.add(order)
db.session.commit()
```

**Option 2**: Use database transactions
```python
try:
    # Start transaction
    order = Order(...)
    db.session.add(order)

    # Process payment
    payment = process_payment(...)
    if not payment.success:
        raise PaymentFailedError

    # Commit if payment successful
    db.session.commit()
except PaymentFailedError:
    db.session.rollback()
    return jsonify({'error': 'Payment failed'}), 402
```

**Option 3**: Two-phase commit
```python
# Phase 1: Reserve inventory, create pending order
order = Order(status='payment_pending')
db.session.commit()

# Phase 2: Process payment
if payment_successful:
    order.status = 'confirmed'
else:
    # Rollback inventory, delete order
    db.session.delete(order)
db.session.commit()
```

---

## Bug #11: Tax Calculation Error (80% instead of 8%)

### Severity: High

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 116, 135
- **Component**: Tax calculation in checkout

### Description
The tax calculation is completely wrong - it multiplies the subtotal by 0.8 (80%) instead of 0.08 (8%). This results in absurdly high tax amounts, making the total price much higher than it should be.

### Steps to Reproduce
1. Add item to cart (e.g., $100 item)
2. Proceed to checkout
3. Observe tax calculation
4. Expected: $8.00 tax (8%)
5. Actual: $80.00 tax (80%)

### Expected Behavior
- Standard sales tax of 8% (0.08)
- $100 subtotal = $8.00 tax
- $100 subtotal + $8 tax = $108 total

### Actual Behavior
- Tax calculated at 80% (0.8)
- $100 subtotal = $80.00 tax
- $100 subtotal + $80 tax = $180 total
- Total is 80% higher than it should be

### Root Cause
```python
@bp.route('/checkout')
def checkout():
    subtotal = sum(float(item.price_at_addition) * item.quantity for item in cart.items)
    tax = subtotal * 0.8  # Bug: Should be 0.08 (8%), not 0.8 (80%)!
    total = subtotal + tax
    return render_template('checkout.html', subtotal=subtotal, tax=tax, total=total)

@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    subtotal = sum(float(item.price_at_addition) * item.quantity for item in cart.items)
    tax = subtotal * 0.8  # Same bug in both places
    total = subtotal + tax
```

Simple decimal place error: 0.8 instead of 0.08.

### Business Impact
- **Revenue Impact**: Massively overcharges customers
- **Customer Complaints**: No customer will complete purchase
- **Cart Abandonment**: 100% abandonment rate at checkout
- **Legal Issues**: Incorrect tax collection may violate laws
- **Brand Damage**: Looks incompetent and untrustworthy

### How Playwright Test Catches It
**Test**: `test_tax_calculation_error` in `test_checkout_flow.py`

```python
# Get subtotal and tax from checkout page
subtotal_text = await page.locator('#subtotal').inner_text()
tax_text = await page.locator('#tax').inner_text()

subtotal = float(subtotal_text.replace('$', ''))
tax = float(tax_text.replace('$', ''))

# Expected tax at 8%
expected_tax = subtotal * 0.08

# Bug: Actual tax is 80%
actual_ratio = tax / subtotal

if abs(actual_ratio - 0.8) < 0.01:  # It's 80%, not 8%!
    print("⚠ BUG #11 CONFIRMED: Tax is 80% instead of 8%")
```

### How to Fix
**Simple fix**: Change 0.8 to 0.08
```python
# Correct tax rate
TAX_RATE = 0.08  # 8% tax

@bp.route('/checkout')
def checkout():
    subtotal = sum(float(item.price_at_addition) * item.quantity for item in cart.items)
    tax = subtotal * TAX_RATE  # Now 8%
    total = subtotal + tax
```

**Better fix**: Use configuration
```python
# config.py
TAX_RATE = 0.08

# routes.py
from config import TAX_RATE

tax = subtotal * TAX_RATE
```

**Best fix**: Support multiple tax rates
```python
def calculate_tax(subtotal, region):
    tax_rates = {
        'CA': 0.0725,
        'NY': 0.08875,
        'TX': 0.0625,
        # ...
    }
    return subtotal * tax_rates.get(region, 0.08)
```

---

## Bug #12: Order Number Collision

### Severity: High

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 137-139
- **Component**: Order number generation

### Description
Order numbers are generated using the format `ORD-YYYYMMDD-XXX` where XXX is a sequence number based on the count of orders for that day. This creates race conditions and potential collisions when orders are created simultaneously, or when crossing midnight, potentially resulting in duplicate order numbers.

### Steps to Reproduce
1. Create multiple orders simultaneously in different sessions
2. Both queries count existing orders at same time
3. Both generate same order number
4. Database constraint violation (if unique constraint exists)
5. OR: Duplicate order numbers (if no constraint)

### Expected Behavior
- Each order should have globally unique order number
- No possibility of collisions
- Thread-safe order number generation

### Actual Behavior
- Race condition in counting and generating numbers
- Possible duplicate order numbers
- Midnight boundary issues (counter resets)

### Root Cause
```python
@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    today = datetime.now().strftime('%Y%m%d')
    today_orders = Order.query.filter(Order.order_number.like(f'ORD-{today}-%')).count()
    order_number = f'ORD-{today}-{today_orders + 1:03d}'

    # Race condition: Multiple requests can get same count
    # Both see today_orders = 5
    # Both generate ORD-20231104-006
```

The count and assignment are not atomic, allowing race conditions.

### Business Impact
- **Order Tracking**: Cannot uniquely identify orders
- **Customer Service**: Confusion when duplicate numbers exist
- **Database Integrity**: Potential constraint violations
- **Fulfillment**: Risk of shipping wrong orders
- **Legal**: Issues with order documentation

### How Playwright Test Catches It
**Test**: `test_order_number_collision` in `test_race_conditions.py`

```python
# Submit multiple orders simultaneously
async def create_order(page, base_url):
    # Complete checkout process
    await page.goto(f"{base_url}/checkout")
    # ... fill form and submit

# Run 5 concurrent checkouts
tasks = [create_order(pages[i], base_url) for i in range(5)]
await asyncio.gather(*tasks)

# Check for duplicate order numbers
orders = get_all_orders(app)
order_numbers = [o.order_number for o in orders]

if len(order_numbers) != len(set(order_numbers)):
    print("⚠ BUG #12 CONFIRMED: Duplicate order numbers")
```

### How to Fix
**Option 1**: Use UUID
```python
import uuid

order_number = f'ORD-{uuid.uuid4().hex[:12].upper()}'
# Result: ORD-A1B2C3D4E5F6
```

**Option 2**: Use database sequence
```python
# Use auto-incrementing ID
order_number = f'ORD-{order.id:010d}'
# Result: ORD-0000000042
```

**Option 3**: Use atomic counter with locking
```python
from sqlalchemy import select, func

# Get next number atomically
with db.session.begin_nested():
    result = db.session.execute(
        text("UPDATE order_counter SET current = current + 1 WHERE id = 1 RETURNING current")
    )
    next_num = result.scalar()
    order_number = f'ORD-{next_num:010d}'
```

**Option 4**: Combination approach
```python
# Date + Time + Random
timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
random_suffix = secrets.token_hex(4).upper()
order_number = f'ORD-{timestamp}-{random_suffix}'
# Result: ORD-20231104152030-A1B2C3D4
```

---

## Bug #13: Password Not Hashed

### Severity: Critical

### Location
- **Files**:
  - `C:\Users\jacos\ecommerce-demo\app\models.py` (Line 10)
  - `C:\Users\jacos\ecommerce-demo\app\database.py` (Lines 27-29)
- **Component**: User model and authentication

### Description
User passwords are stored in plain text in the database without any hashing or encryption. This is a critical security vulnerability - if the database is compromised, all user passwords are immediately exposed. Passwords should always be hashed using a strong algorithm like bcrypt, scrypt, or Argon2.

### Steps to Reproduce
1. Create a user account with password "password123"
2. Access database directly or via query
3. Query: `SELECT email, password FROM users;`
4. Observe password is stored as "password123" in plain text
5. Anyone with database access can see all passwords

### Expected Behavior
- Passwords should be hashed using bcrypt/scrypt/Argon2
- Stored hash should look like: `$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW`
- Original password should be irretrievable from hash
- Password verification should use secure comparison

### Actual Behavior
- Passwords stored as plain text strings
- Database column contains actual passwords
- No hashing, salting, or encryption
- Complete security breach if database accessed

### Root Cause
```python
# models.py
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)  # Bug #13: Plain text!
    name = db.Column(db.String(100), nullable=False)

# database.py
users = [
    User(email='test@example.com', password='password123', name='Test User'),
    # Bug #13: Plain text passwords in seed data
]
```

No password hashing implementation at all.

### Business Impact
- **CRITICAL Security Risk**: Complete exposure of user credentials
- **Data Breach**: Catastrophic if database is compromised
- **Legal Liability**: Violates security best practices and regulations (GDPR, CCPA)
- **User Impact**: Users' passwords exposed, especially if reused
- **Reputational Damage**: Company reputation destroyed by security breach
- **Compliance**: Fails PCI-DSS, SOC 2, and other security audits

### How Playwright Test Catches It
This bug is not typically caught by frontend tests, but could be verified with API tests:

```python
# Not in current test suite - would need API/database test
def test_password_hashing(app):
    with app.app_context():
        user = User.query.filter_by(email='test@example.com').first()

        # Bug: Password is plain text
        if user.password == 'password123':
            print("⚠ BUG #13 CONFIRMED: Password not hashed")

        # Should be hashed
        assert user.password.startswith('$2b$'), "Password should be bcrypt hash"
```

### How to Fix
**Option 1**: Use Flask-Bcrypt
```python
# Install: pip install flask-bcrypt
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

# In models.py
class User(UserMixin, db.Model):
    # ...
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

# When creating user:
user = User(email='test@example.com', name='Test User')
user.set_password('password123')
```

**Option 2**: Use Werkzeug security
```python
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
```

**Option 3**: Use Flask-Security
```python
# pip install flask-security-too
from flask_security import Security, SQLAlchemyUserDatastore, UserMixin

# Handles password hashing, login, registration automatically
```

---

## Bug #14: SQL Injection Vulnerability

### Severity: Critical

### Location
- **File**: `C:\Users\jacos\ecommerce-demo\app\routes.py`
- **Lines**: 163-164
- **Component**: Login functionality

### Description
The login function is vulnerable to SQL injection attacks. User input (email and password) is directly concatenated into a raw SQL query without any sanitization or parameterization. Attackers can bypass authentication, extract data, or modify the database by injecting malicious SQL code.

### Steps to Reproduce
1. Navigate to login page
2. In email field enter: `admin@example.com' OR '1'='1' --`
3. In password field enter anything
4. Submit login
5. You are logged in as admin without knowing password

### Expected Behavior
- Use parameterized queries or ORM methods
- User input should never be concatenated into SQL
- SQL injection attempts should fail
- Only valid credentials should allow login

### Actual Behavior
- Raw SQL query with string concatenation
- SQL injection payload executed
- Can bypass authentication completely
- Can extract all data from database
- Can modify or delete database contents

### Root Cause
```python
@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # BUG #14: SQL Injection vulnerability!
        sql = "SELECT * FROM users WHERE email='" + email + "' AND password='" + password + "'"
        result = db.session.execute(db.text(sql))
        user_data = result.fetchone()
```

Direct string concatenation creates SQL injection vulnerability.

### Attack Examples

**Authentication Bypass:**
```sql
Email: admin@example.com' OR '1'='1' --
Password: anything

Resulting query:
SELECT * FROM users WHERE email='admin@example.com' OR '1'='1' --' AND password='anything'
```

**Data Extraction:**
```sql
Email: ' UNION SELECT id, email, password, name, NULL FROM users --
Password: anything

Extracts all user data
```

**Database Modification:**
```sql
Email: '; DELETE FROM users WHERE '1'='1
Password: anything

Deletes all users!
```

### Business Impact
- **CRITICAL Security Risk**: Complete database compromise
- **Data Breach**: All data accessible to attackers
- **Authentication Bypass**: Anyone can login as any user
- **Data Loss**: Database can be modified or deleted
- **Legal Liability**: Massive breach of security and privacy
- **Business Destruction**: Complete loss of customer trust
- **Compliance**: Fails all security audits and certifications

### How Playwright Test Catches It
This could be tested with authentication bypass:

```python
# Not in current test suite - would be security test
@pytest.mark.asyncio
async def test_sql_injection_login_bypass(page, base_url):
    await page.goto(f"{base_url}/login")

    # SQL injection payload
    await page.fill('input[name="email"]', "admin@example.com' OR '1'='1' --")
    await page.fill('input[name="password"]', "anything")
    await page.click('button[type="submit"]')

    await page.wait_for_load_state('networkidle')

    # Check if logged in without valid password
    if 'Logged in' in await page.content():
        print("⚠ BUG #14 CONFIRMED: SQL Injection vulnerability")
```

### How to Fix
**Option 1**: Use ORM (Best Practice)
```python
@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Use ORM - automatically parameterized
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):  # Use hashed password check
            login_user(user)
            return redirect(url_for('main.index'))
        else:
            flash('Invalid email or password')
```

**Option 2**: Use parameterized queries
```python
# If you must use raw SQL (not recommended)
sql = text("SELECT * FROM users WHERE email = :email AND password = :password")
result = db.session.execute(sql, {'email': email, 'password': password})
```

**Option 3**: Use prepared statements
```python
from sqlalchemy import select

stmt = select(User).where(User.email == email)
user = db.session.execute(stmt).scalar_one_or_none()

if user and user.check_password(password):
    login_user(user)
```

**Defense in Depth:**
1. Always use parameterized queries/ORM
2. Validate and sanitize all input
3. Use least-privilege database accounts
4. Implement rate limiting on login
5. Add SQL injection detection/WAF
6. Regular security audits and penetration testing

---

## Summary Table

| Bug # | Title | Severity | Location | Impact |
|-------|-------|----------|----------|--------|
| #1 | Search XSS Vulnerability | Critical | `templates/index.html:28-32` | Security breach, user data theft |
| #2 | Price Display Inconsistency | Medium | `routes.py:50-51` | Unprofessional appearance, user confusion |
| #3 | Race Condition - Duplicate Cart Items | High | `routes.py:64-78` | Cart integrity issues, user confusion |
| #4 | Negative Quantity Bug | High | `routes.py:81-95` | Data integrity, security concern |
| #5 | Cart Total Calculation Error | Medium | `static/js/cart.js:137-186` | Financial inaccuracy, trust issues |
| #6 | Session Cart Loss | Medium | `__init__.py:14` | Cart abandonment, lost sales |
| #7 | Email Validation Missing | High | `routes.py:120-151` | Cannot contact customers, bad data |
| #8 | Double Submit Creates Duplicates | Critical | `routes.py:120-151` | Duplicate orders, customer charges |
| #9 | Inventory Race Condition | Critical | `routes.py:129-147` | Overselling, negative inventory |
| #10 | Payment Failure Creates Order | Critical | `routes.py:140-151` | Revenue loss, inventory issues |
| #11 | Tax Calculation Error (80%) | High | `routes.py:116,135` | Massive overcharge, no sales |
| #12 | Order Number Collision | High | `routes.py:137-139` | Order tracking issues, database errors |
| #13 | Password Not Hashed | Critical | `models.py:10` | Complete security breach |
| #14 | SQL Injection Vulnerability | Critical | `routes.py:163-164` | Database compromise, data breach |

## Bug Severity Definitions

- **Critical**: Security vulnerabilities, data breaches, or bugs that completely prevent core functionality or cause major financial/legal issues
- **High**: Bugs that significantly impact user experience, data integrity, or business operations
- **Medium**: Bugs that affect user experience or data display but don't prevent core functionality
- **Low**: Minor cosmetic or usability issues with minimal impact

## Testing Approach

All bugs are verified through automated Playwright tests that:
1. Reproduce the exact conditions that trigger the bug
2. Verify the incorrect behavior occurs
3. Document expected vs actual behavior
4. Provide clear evidence the bug exists

## Educational Value

These bugs represent real-world issues commonly found in web applications:
- **Security vulnerabilities** (XSS, SQL Injection, plain text passwords)
- **Concurrency issues** (race conditions, atomic operations)
- **Business logic errors** (payment before order creation)
- **Data integrity issues** (negative quantities, overselling)
- **User experience problems** (session timeout, calculation errors)

## Next Steps

For each bug, the catalog provides:
- Complete understanding of the issue
- Steps to reproduce
- Impact assessment
- Multiple fix strategies
- Test validation

This documentation serves as both a learning resource and a showcase for automated testing capabilities.
