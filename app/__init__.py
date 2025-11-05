"""
Flask Application Factory
Creates and configures the Flask application with intentional bugs
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'dev-secret-key-not-for-production'
    
    # Use /tmp for database on Render (only writable location)
    # Falls back to local instance/ folder for development
    if os.environ.get('RENDER'):
        db_path = '/tmp/ecommerce.db'
    else:
        os.makedirs('instance', exist_ok=True)
        db_path = 'instance/ecommerce.db'
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # BUG #6: Session timeout set very short (100 seconds) for testing
    app.config['PERMANENT_SESSION_LIFETIME'] = 100
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    
    # Import models after db initialization
    from app.models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register routes
    from app import routes
    app.register_blueprint(routes.bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app
