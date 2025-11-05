"""
E-Commerce Demo Application Entry Point
This demo intentionally contains bugs to showcase automation testing capabilities
"""
import os
import sys
import argparse
from app import create_app, db
from app.models import Product, User
from faker import Faker

fake = Faker()

def init_database():
    """Initialize database with sample data including intentional edge cases"""
    app = create_app()
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        
        print("Creating sample products...")
        
        # Electronics - with various stock levels for testing
        products = [
            # Products with only 1 item (for race condition testing)
            Product(name="Gaming Laptop Pro", description="High-performance gaming laptop with RTX 4080",
                   price=1999.99, stock_quantity=1, category="Electronics", 
                   image_url="https://via.placeholder.com/300x300?text=Gaming+Laptop"),
            Product(name="Wireless Mouse Elite", description="Ergonomic wireless mouse with 6 buttons",
                   price=49.99, stock_quantity=1, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=Wireless+Mouse"),
            Product(name="4K Monitor UltraWide", description="34-inch curved 4K monitor",
                   price=599.99, stock_quantity=1, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=4K+Monitor"),
            
            # Out of stock items (for testing)
            Product(name="VR Headset Pro", description="Virtual reality headset with controllers",
                   price=399.99, stock_quantity=0, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=VR+Headset"),
            Product(name="Smart Watch Ultra", description="Fitness tracking smartwatch",
                   price=299.99, stock_quantity=0, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=Smart+Watch"),
            
            # Normal stock items
            Product(name="Mechanical Keyboard RGB", description="Cherry MX switches, RGB backlight",
                   price=149.99, stock_quantity=25, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=Keyboard"),
            Product(name="Noise-Cancelling Headphones", description="Premium ANC headphones",
                   price=279.99, stock_quantity=15, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=Headphones"),
            Product(name="USB-C Hub 7-in-1", description="Multi-port USB-C adapter",
                   price=39.99, stock_quantity=50, category="Electronics",
                   image_url="https://via.placeholder.com/300x300?text=USB+Hub"),
            
            # Clothing
            Product(name="Classic Cotton T-Shirt", description="100% cotton, various colors",
                   price=19.99, stock_quantity=100, category="Clothing",
                   image_url="https://via.placeholder.com/300x300?text=T-Shirt"),
            Product(name="Slim Fit Jeans", description="Comfortable denim jeans",
                   price=59.99, stock_quantity=45, category="Clothing",
                   image_url="https://via.placeholder.com/300x300?text=Jeans"),
            Product(name="Winter Jacket", description="Warm winter jacket with hood",
                   price=129.99, stock_quantity=20, category="Clothing",
                   image_url="https://via.placeholder.com/300x300?text=Jacket"),
            Product(name="Running Shoes", description="Lightweight running shoes",
                   price=89.99, stock_quantity=30, category="Clothing",
                   image_url="https://via.placeholder.com/300x300?text=Shoes"),
            
            # Home & Kitchen
            Product(name="Coffee Maker Deluxe", description="12-cup programmable coffee maker",
                   price=79.99, stock_quantity=18, category="Home",
                   image_url="https://via.placeholder.com/300x300?text=Coffee+Maker"),
            Product(name="Blender Pro 1000", description="High-speed blender for smoothies",
                   price=119.99, stock_quantity=22, category="Home",
                   image_url="https://via.placeholder.com/300x300?text=Blender"),
            Product(name="LED Desk Lamp", description="Adjustable LED lamp with USB charging",
                   price=34.99, stock_quantity=40, category="Home",
                   image_url="https://via.placeholder.com/300x300?text=Desk+Lamp"),
            Product(name="Vacuum Cleaner Robot", description="Smart robotic vacuum",
                   price=249.99, stock_quantity=12, category="Home",
                   image_url="https://via.placeholder.com/300x300?text=Robot+Vacuum"),
            
            # Books
            Product(name="Python Crash Course", description="Hands-on programming guide",
                   price=29.99, stock_quantity=35, category="Books",
                   image_url="https://via.placeholder.com/300x300?text=Python+Book"),
            Product(name="Clean Code", description="A handbook of agile software craftsmanship",
                   price=34.99, stock_quantity=28, category="Books",
                   image_url="https://via.placeholder.com/300x300?text=Clean+Code"),
            Product(name="Test Automation Guide", description="Complete guide to test automation",
                   price=39.99, stock_quantity=0, category="Books",
                   image_url="https://via.placeholder.com/300x300?text=Test+Book"),
        ]
        
        db.session.add_all(products)
        
        # Create test users
        print("Creating test users...")
        test_user = User(
            email="test@example.com",
            name="Test User",
            password="password123"  # BUG #13: Plain text password (not hashed)
        )
        admin_user = User(
            email="admin@example.com",
            name="Admin User",
            password="admin123"  # BUG #13: Plain text password
        )
        
        db.session.add_all([test_user, admin_user])
        db.session.commit()
        
        print(f"✓ Created {len(products)} products")
        print(f"✓ Created 2 test users")
        print("\nTest users:")
        print("  - test@example.com / password123")
        print("  - admin@example.com / admin123")
        print("\nDatabase initialized successfully!")

def main():
    parser = argparse.ArgumentParser(description='E-Commerce Demo Application')
    parser.add_argument('--init-db', action='store_true', help='Initialize database with sample data')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the application on')
    parser.add_argument('--debug', action='store_true', help='Run in debug mode')
    
    args = parser.parse_args()
    
    if args.init_db:
        init_database()
    else:
        app = create_app()
        print(f"\n🛒 E-Commerce Demo Server Starting...")
        print(f"📍 Running on http://localhost:{args.port}")
        print(f"⚠️  This application contains intentional bugs for testing purposes\n")
        app.run(host='0.0.0.0', port=args.port, debug=args.debug)

if __name__ == '__main__':
    import sys
    # Check if we should seed the database
    if '--seed-db' in sys.argv or '--init-db' in sys.argv:
        init_database()
        sys.exit(0)
    
    # Run the development server
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    print(f"\n🛒 E-Commerce Demo Server Starting...")
    print(f"📍 Running on http://0.0.0.0:{port}")
    print(f"⚠️  This application contains intentional bugs for testing purposes\n")
    app.run(host='0.0.0.0', port=port, debug=False)
else:
    # For gunicorn/production servers (Render)
    import os
    app = create_app()
    
    # Initialize database on first run
    with app.app_context():
        try:
            db.create_all()
            # Seed database if empty
            if Product.query.count() == 0:
                print("📦 Database is empty, seeding with sample data...")
                products = [
                    Product(name="Gaming Laptop Pro", description="High-performance gaming laptop",
                           price=1999.99, stock_quantity=1, category="Electronics", 
                           image_url="https://via.placeholder.com/300x300?text=Gaming+Laptop"),
                    Product(name="Wireless Mouse Elite", description="Ergonomic wireless mouse",
                           price=49.99, stock_quantity=1, category="Electronics",
                           image_url="https://via.placeholder.com/300x300?text=Wireless+Mouse"),
                    Product(name="4K Monitor UltraWide", description="34-inch curved 4K monitor",
                           price=599.99, stock_quantity=1, category="Electronics",
                           image_url="https://via.placeholder.com/300x300?text=4K+Monitor"),
                    Product(name="Mechanical Keyboard RGB", description="Cherry MX switches",
                           price=149.99, stock_quantity=25, category="Electronics",
                           image_url="https://via.placeholder.com/300x300?text=Keyboard"),
                    Product(name="Noise-Cancelling Headphones", description="Premium ANC headphones",
                           price=279.99, stock_quantity=15, category="Electronics",
                           image_url="https://via.placeholder.com/300x300?text=Headphones"),
                    Product(name="Classic Cotton T-Shirt", description="100% cotton",
                           price=19.99, stock_quantity=100, category="Clothing",
                           image_url="https://via.placeholder.com/300x300?text=T-Shirt"),
                    Product(name="Slim Fit Jeans", description="Comfortable denim jeans",
                           price=59.99, stock_quantity=45, category="Clothing",
                           image_url="https://via.placeholder.com/300x300?text=Jeans"),
                    Product(name="Coffee Maker Deluxe", description="12-cup programmable",
                           price=79.99, stock_quantity=18, category="Home",
                           image_url="https://via.placeholder.com/300x300?text=Coffee+Maker"),
                    Product(name="Python Crash Course", description="Programming guide",
                           price=29.99, stock_quantity=35, category="Books",
                           image_url="https://via.placeholder.com/300x300?text=Python+Book"),
                ]
                db.session.add_all(products)
                
                # Add test users
                test_user = User(email="test@example.com", name="Test User", password="password123")
                admin_user = User(email="admin@example.com", name="Admin User", password="admin123")
                db.session.add_all([test_user, admin_user])
                
                db.session.commit()
                print(f"✅ Seeded database with {len(products)} products and 2 users")
        except Exception as e:
            print(f"⚠️  Database setup: {e}")
