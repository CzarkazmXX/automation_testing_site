from . import db
from .models import User, Product, Cart, CartItem, Order, OrderItem
from faker import Faker
import random

fake = Faker()

def init_database():
    """Initialize database with tables"""
    db.create_all()
    print("Database tables created successfully!")

def seed_database():
    """Seed database with sample data"""
    
    # Clear existing data
    db.session.query(OrderItem).delete()
    db.session.query(Order).delete()
    db.session.query(CartItem).delete()
    db.session.query(Cart).delete()
    db.session.query(Product).delete()
    db.session.query(User).delete()
    db.session.commit()
    
    # Create sample users
    users = [
        User(email='test@example.com', password='password123', name='Test User'),  # Bug #13: Plain text password
        User(email='admin@example.com', password='admin123', name='Admin User'),
        User(email='demo@example.com', password='demo123', name='Demo User'),
    ]
    
    for user in users:
        db.session.add(user)
    
    # Create products with intentional stock levels for testing
    products_data = [
        # Electronics
        {'name': 'Premium Laptop', 'description': 'High-performance laptop with 16GB RAM', 'price': 999.99, 'stock_quantity': 1, 'category': 'Electronics', 'image_url': 'https://via.placeholder.com/300x200?text=Laptop'},
        {'name': 'Smartphone Pro', 'description': 'Latest smartphone with amazing camera', 'price': 699.99, 'stock_quantity': 1, 'category': 'Electronics', 'image_url': 'https://via.placeholder.com/300x200?text=Phone'},
        {'name': 'Wireless Headphones', 'description': 'Noise-canceling wireless headphones', 'price': 149.99, 'stock_quantity': 1, 'category': 'Electronics', 'image_url': 'https://via.placeholder.com/300x200?text=Headphones'},
        {'name': 'Smart Watch', 'description': 'Fitness tracking smartwatch', 'price': 299.99, 'stock_quantity': 0, 'category': 'Electronics', 'image_url': 'https://via.placeholder.com/300x200?text=Watch'},
        {'name': 'Tablet Device', 'description': '10-inch tablet for work and play', 'price': 449.99, 'stock_quantity': 15, 'category': 'Electronics', 'image_url': 'https://via.placeholder.com/300x200?text=Tablet'},
        
        # Clothing
        {'name': 'Classic T-Shirt', 'description': 'Comfortable cotton t-shirt', 'price': 19.99, 'stock_quantity': 50, 'category': 'Clothing', 'image_url': 'https://via.placeholder.com/300x200?text=T-Shirt'},
        {'name': 'Denim Jeans', 'description': 'Stylish blue denim jeans', 'price': 49.99, 'stock_quantity': 30, 'category': 'Clothing', 'image_url': 'https://via.placeholder.com/300x200?text=Jeans'},
        {'name': 'Winter Jacket', 'description': 'Warm winter jacket with hood', 'price': 89.99, 'stock_quantity': 0, 'category': 'Clothing', 'image_url': 'https://via.placeholder.com/300x200?text=Jacket'},
        {'name': 'Running Shoes', 'description': 'Lightweight running shoes', 'price': 79.99, 'stock_quantity': 25, 'category': 'Clothing', 'image_url': 'https://via.placeholder.com/300x200?text=Shoes'},
        {'name': 'Baseball Cap', 'description': 'Adjustable baseball cap', 'price': 24.99, 'stock_quantity': 100, 'category': 'Clothing', 'image_url': 'https://via.placeholder.com/300x200?text=Cap'},
        
        # Home
        {'name': 'Coffee Maker', 'description': 'Programmable coffee maker', 'price': 79.99, 'stock_quantity': 20, 'category': 'Home', 'image_url': 'https://via.placeholder.com/300x200?text=Coffee+Maker'},
        {'name': 'Blender Pro', 'description': 'High-speed blender for smoothies', 'price': 59.99, 'stock_quantity': 0, 'category': 'Home', 'image_url': 'https://via.placeholder.com/300x200?text=Blender'},
        {'name': 'Desk Lamp', 'description': 'LED desk lamp with adjustable brightness', 'price': 39.99, 'stock_quantity': 40, 'category': 'Home', 'image_url': 'https://via.placeholder.com/300x200?text=Lamp'},
        {'name': 'Vacuum Cleaner', 'description': 'Cordless vacuum cleaner', 'price': 199.99, 'stock_quantity': 0, 'category': 'Home', 'image_url': 'https://via.placeholder.com/300x200?text=Vacuum'},
        {'name': 'Air Purifier', 'description': 'HEPA air purifier for clean air', 'price': 149.99, 'stock_quantity': 12, 'category': 'Home', 'image_url': 'https://via.placeholder.com/300x200?text=Air+Purifier'},
        
        # Books
        {'name': 'Python Programming', 'description': 'Complete guide to Python programming', 'price': 29.99, 'stock_quantity': 60, 'category': 'Books', 'image_url': 'https://via.placeholder.com/300x200?text=Python+Book'},
        {'name': 'Test Automation Guide', 'description': 'Master test automation with Playwright', 'price': 34.99, 'stock_quantity': 45, 'category': 'Books', 'image_url': 'https://via.placeholder.com/300x200?text=Testing+Book'},
        {'name': 'Web Development', 'description': 'Modern web development techniques', 'price': 39.99, 'stock_quantity': 0, 'category': 'Books', 'image_url': 'https://via.placeholder.com/300x200?text=Web+Dev+Book'},
        {'name': 'Machine Learning', 'description': 'Introduction to machine learning', 'price': 44.99, 'stock_quantity': 35, 'category': 'Books', 'image_url': 'https://via.placeholder.com/300x200?text=ML+Book'},
        {'name': 'Data Science', 'description': 'Data science with Python', 'price': 42.99, 'stock_quantity': 28, 'category': 'Books', 'image_url': 'https://via.placeholder.com/300x200?text=Data+Science'},
    ]
    
    for product_data in products_data:
        product = Product(**product_data)
        db.session.add(product)
    
    db.session.commit()
    print(f"Database seeded successfully!")
    print(f"- Created {len(users)} users")
    print(f"- Created {len(products_data)} products")
    print(f"- Products with stock=1 (for race condition testing): 3")
    print(f"- Products with stock=0 (for out-of-stock testing): 5")
