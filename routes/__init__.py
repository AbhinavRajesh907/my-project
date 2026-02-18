"""
Routes package initialization
"""
from flask import Blueprint

# Create Blueprints
auth_bp = Blueprint('auth', __name__)
tasks_bp = Blueprint('tasks', __name__)

# Import routes to register them with blueprints
from routes import auth, tasks
