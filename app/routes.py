"""
Application Routes
Contains all Flask routes with intentional bugs for testing
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, flash
from flask_login import login_user, logout_user, login_required, current_user
from . import db
from .models import Product, Cart, CartItem, Order, OrderItem, User
from datetime import datetime
import time
import random
import uuid

bp = Blueprint('main', __name__)

# Helper function to get or create cart
def get_or_create_cart():
    """Get existing cart or create new one"""
    if current_user.is_authenticated:
        cart = Cart.query.filter_by(user_id=current_user.id).first()
        if not cart:
            cart = Cart(user_id=current_user.id)
            db.session.add(cart)
            db.session.commit()
    else:
        # Guest cart using session
        if 'cart_session_id' not in session:
            session['cart_session_id'] = str(uuid.uuid4())
        
        cart = Cart.query.filter_by(session_id=session['cart_session_id']).first()
        if not cart:
            cart = Cart(session_id=session['cart_session_id'])
            db.session.add(cart)
            db.session.commit()
    
    return cart

@bp.route('/')
def index():
    """Homepage with product listing"""
    category = request.args.get('category')
    search = request.args.get('search', '')
    
    query = Product.query
    
    if category:
        query = query.filter_by(category=category)
    
    # BUG #1: Search XSS vulnerability - no sanitization
    if search:
        query = query.filter(Product.name.contains(search) | Product.description.contains(search))
    
    products = query.all()
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories]
    
    return render_template('index.html', products=products, categories=categories, search=search)

@bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = Product.query.get_or_404(product_id)
    # BUG #2: Price display inconsistency - sometimes shows extra decimal
    return render_template('product.html', product=product)

@bp.route('/cart')
def cart():
    """Shopping cart page"""
    cart_obj = get_or_create_cart()
    
    # Calculate totals
    subtotal = sum(item.price_at_addition * item.quantity for item in cart_obj.items)
    
    return render_template('cart.html', cart=cart_obj, subtotal=subtotal)

@bp.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    """Add item to cart - BUG #3: Race condition on rapid clicks"""
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)
    
    # BUG #4: No backend validation for negative quantity
    # Frontend validates, but this can be bypassed
    
    product = Product.query.get_or_404(product_id)
    cart_obj = get_or_create_cart()
    
    # BUG #3: No transaction locking - race condition
    # Check if item already in cart
    existing_item = CartItem.query.filter_by(
        cart_id=cart_obj.id,
        product_id=product_id
    ).first()
    
    # Small delay to make race condition more likely
    time.sleep(0.1)
    
    if existing_item:
        # Should increment quantity, but race condition can create duplicates
        existing_item.quantity += quantity
    else:
        # Create new cart item
        cart_item = CartItem(
            cart_id=cart_obj.id,
            product_id=product_id,
            quantity=quantity,
            price_at_addition=product.price
        )
        db.session.add(cart_item)
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Added to cart'})

@bp.route('/api/cart/update', methods=['POST'])
def update_cart():
    """Update cart item quantity"""
    data = request.get_json()
    item_id = data.get('item_id')
    quantity = data.get('quantity')
    
    # BUG #4: Still no validation for negative quantities
    
    cart_item = CartItem.query.get_or_404(item_id)
    cart_item.quantity = quantity
    db.session.commit()
    
    return jsonify({'success': True})

@bp.route('/api/cart/remove/<int:item_id>', methods=['POST'])
def remove_from_cart(item_id):
    """Remove item from cart"""
    cart_item = CartItem.query.get_or_404(item_id)
    db.session.delete(cart_item)
    db.session.commit()
    
    return jsonify({'success': True})

@bp.route('/checkout')
def checkout():
    """Checkout page"""
    cart_obj = get_or_create_cart()
    
    if not cart_obj.items:
        flash('Your cart is empty')
        return redirect(url_for('main.index'))
    
    # Calculate order totals with BUG #11
    subtotal = sum(item.price_at_addition * item.quantity for item in cart_obj.items)
    tax = subtotal * 0.8  # BUG #11: Should be 0.08 (8%) not 0.8 (80%)
    total = subtotal + tax
    
    return render_template('checkout.html', 
                         cart=cart_obj, 
                         subtotal=subtotal,
                         tax=tax,
                         total=total)

@bp.route('/api/checkout', methods=['POST'])
def process_checkout():
    """Process checkout - MULTIPLE BUGS HERE"""
    data = request.get_json()
    
    # BUG #7: No email validation
    email = data.get('email')
    name = data.get('name')
    address = data.get('address')
    
    cart_obj = get_or_create_cart()
    
    if not cart_obj.items:
        return jsonify({'error': 'Cart is empty'}), 400
    
    # BUG #9: Race condition - check stock without locking
    for item in cart_obj.items:
        product = Product.query.get(item.product_id)
        if product.stock_quantity < item.quantity:
            return jsonify({'error': f'Insufficient stock for {product.name}'}), 400
    
    # BUG #9: Sleep to create larger race condition window
    time.sleep(2)
    
    # Calculate totals (with tax bug)
    subtotal = sum(item.price_at_addition * item.quantity for item in cart_obj.items)
    tax = subtotal * 0.8  # BUG #11: Wrong tax calculation
    total = subtotal + tax
    
    # Generate order number - BUG #12: Can have collisions
    date_str = datetime.now().strftime('%Y%m%d')
    order_count = Order.query.filter(Order.order_number.like(f'ORD-{date_str}%')).count()
    order_number = f'ORD-{date_str}-{order_count + 1:03d}'
    
    # Create order
    order = Order(
        order_number=order_number,
        user_id=current_user.id if current_user.is_authenticated else None,
        email=email,
        total_amount=total,
        shipping_address=address,
        status='pending'
    )
    db.session.add(order)
    db.session.flush()  # Get order ID
    
    # Add order items and reduce stock
    for item in cart_obj.items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price_at_purchase=item.price_at_addition
        )
        db.session.add(order_item)
        
        # BUG #9: Reduce stock without proper locking
        product = Product.query.get(item.product_id)
        product.stock_quantity -= item.quantity
    
    # BUG #10: Simulate payment processing (50% failure rate)
    payment_success = random.choice([True, False])
    
    if payment_success:
        order.status = 'completed'
        order.payment_status = 'paid'
    else:
        # BUG #10: Order still created even on payment failure
        order.status = 'pending'  # Should be 'failed'
        order.payment_status = 'failed'
    
    # Commit everything
    db.session.commit()
    
    # Clear cart
    for item in cart_obj.items:
        db.session.delete(item)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'order_number': order_number,
        'payment_success': payment_success
    })

@bp.route('/confirmation/<order_number>')
def confirmation(order_number):
    """Order confirmation page"""
    order = Order.query.filter_by(order_number=order_number).first_or_404()
    return render_template('confirmation.html', order=order)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page with SQL injection vulnerability"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # BUG #14: SQL Injection vulnerability
        query = f"SELECT * FROM users WHERE email='{email}' AND password='{password}'"
        result = db.session.execute(db.text(query)).fetchone()
        
        if result:
            user = User.query.get(result[0])
            login_user(user)
            flash('Logged in successfully!')
            return redirect(url_for('main.index'))
        else:
            flash('Invalid credentials')
    
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('Logged out successfully')
    return redirect(url_for('main.index'))
