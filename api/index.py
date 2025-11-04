import os
import sys
from pathlib import Path

# CRITICAL: Add parent to path FIRST
sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ['VERCEL'] = '1'

# Now we can use the app factory
from app import create_app, db

# Create app
app = create_app()

# Initialize database in app context
with app.app_context():
    try:
        db.create_all()
        
        from app.models import Product
        if Product.query.count() == 0:
            from app.database import seed_database
            seed_database()
    except:
        pass  # Ignore errors on startup
