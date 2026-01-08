"""
Authentication and Authorization Module
Handles user login, role-based access control
"""

from functools import wraps
from flask import session, jsonify, redirect, url_for
import json
import os
from config import get_config

# Get configuration
config = get_config()

def load_users():
    """Load users from file or return defaults from config"""
    users_file = os.path.join(config.DATA_DIR, 'users.json')
    if os.path.exists(users_file):
        try:
            with open(users_file, 'r') as f:
                return json.load(f)
        except:
            pass
    return config.DEFAULT_USERS

def save_users(users):
    """Save users to file"""
    users_file = os.path.join(config.DATA_DIR, 'users.json')
    os.makedirs(os.path.dirname(users_file), exist_ok=True)
    with open(users_file, 'w') as f:
        json.dump(users, f, indent=2)

def authenticate_user(username, password):
    """Authenticate user credentials"""
    users = load_users()
    
    for user_key, user_data in users.items():
        if user_data['username'] == username and user_data['password'] == password:
            return user_data
    
    return None

def get_user_role(user_id):
    """Get user role by ID"""
    users = load_users()
    
    for user_data in users.values():
        if user_data['id'] == user_id:
            return user_data['role']
    
    return None

def require_auth(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def require_role(required_role):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return jsonify({'error': 'Authentication required'}), 401
            
            user_role = get_user_role(session['user_id'])
            
            # Admin has access to everything
            if user_role == 'admin':
                return f(*args, **kwargs)
            
            # Check specific role
            if user_role != required_role:
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def get_user_permissions(role):
    """Get permissions based on user role"""
    permissions = {
        'admin': [
            'view_dashboard',
            'upload_data',
            'manage_users',
            'view_all_students',
            'generate_reports',
            'manage_alerts'
        ],
        'teacher': [
            'view_dashboard',
            'view_students',
            'generate_predictions',
            'view_alerts'
        ],
        'analyst': [
            'view_dashboard',
            'upload_data',
            'view_all_students',
            'generate_reports',
            'advanced_analytics'
        ],
        'student': [
            'view_own_data',
            'view_predictions'
        ]
    }
    
    return permissions.get(role, [])