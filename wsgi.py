"""
WSGI entry point for production servers (Gunicorn/Render)
"""
import os
from app import create_app, db
from app.models import Product, User

# Create the Flask app
app = create_app()

# Initialize database on startup
with app.app_context():
    try:
        db.create_all()
        
        # Seed database if empty
        if Product.query.count() == 0:
            print("📦 Seeding database with sample data...")
            
            products = [
                Product(name="Gaming Laptop Pro", description="High-performance gaming laptop",
                       price=1999.99, stock_quantity=10, category="Electronics", 
                       image_url="https://via.placeholder.com/300x300?text=Gaming+Laptop"),
                Product(name="Wireless Mouse Elite", description="Ergonomic wireless mouse",
                       price=49.99, stock_quantity=25, category="Electronics",
                       image_url="https://via.placeholder.com/300x300?text=Wireless+Mouse"),
                Product(name="4K Monitor", description="34-inch curved monitor",
                       price=599.99, stock_quantity=15, category="Electronics",
                       image_url="https://via.placeholder.com/300x300?text=4K+Monitor"),
                Product(name="Mechanical Keyboard", description="RGB backlit keyboard",
                       price=149.99, stock_quantity=30, category="Electronics",
                       image_url="https://via.placeholder.com/300x300?text=Keyboard"),
                Product(name="Headphones", description="Noise-cancelling headphones",
                       price=279.99, stock_quantity=20, category="Electronics",
                       image_url="https://via.placeholder.com/300x300?text=Headphones"),
                Product(name="T-Shirt", description="100% cotton t-shirt",
                       price=19.99, stock_quantity=100, category="Clothing",
                       image_url="https://via.placeholder.com/300x300?text=T-Shirt"),
                Product(name="Jeans", description="Slim fit jeans",
                       price=59.99, stock_quantity=50, category="Clothing",
                       image_url="https://via.placeholder.com/300x300?text=Jeans"),
                Product(name="Coffee Maker", description="12-cup coffee maker",
                       price=79.99, stock_quantity=25, category="Home",
                       image_url="https://via.placeholder.com/300x300?text=Coffee+Maker"),
                Product(name="Python Book", description="Learn Python programming",
                       price=29.99, stock_quantity=40, category="Books",
                       image_url="https://via.placeholder.com/300x300?text=Python+Book"),
            ]
            
            db.session.add_all(products)
            
            # Add test users
            test_user = User(email="test@example.com", name="Test User", password="password123")
            admin_user = User(email="admin@example.com", name="Admin User", password="admin123")
            db.session.add_all([test_user, admin_user])
            
            db.session.commit()
            print(f"✅ Database seeded with {len(products)} products and 2 users")
        else:
            print(f"✅ Database already contains {Product.query.count()} products")
            
    except Exception as e:
        print(f"⚠️  Database initialization: {e}")
        print("App will start but may have limited functionality")

if __name__ == "__main__":
    # For local development
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
