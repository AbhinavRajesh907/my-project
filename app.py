"""
CloudQuest Task Manager - Main Application File
"""
import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import config
from models import db, User


# Initialize Flask-Login
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'


def create_app(config_name=None):
    """
    Application factory pattern for creating Flask app instance.
    
    Args:
        config_name: Name of configuration (development, production, testing)
    
    Returns:
        Flask application instance
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Register Blueprints
    from routes.auth import auth_bp
    from routes.tasks import tasks_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(tasks_bp, url_prefix='/tasks')
    
    # Home route
    @app.route('/')
    def home():
        return render_template('home.html')
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login."""
    return User.query.get(int(user_id))


# Create the application instance
app = create_app()


if __name__ == '__main__':
    app.run(debug=True)
