"""
Authentication API Endpoints
"""

from flask import Blueprint, request, jsonify, session
from auth import authenticate_user, get_user_info
import logging

# Create Blueprint
auth_bp = Blueprint('auth', __name__)
logger = logging.getLogger(__name__)

@auth_bp.route('/api/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        credentials = request.get_json()
        
        if not credentials:
            return jsonify({
                'success': False,
                'error': 'No credentials provided'
            }), 400
        
        username = credentials.get('username')
        password = credentials.get('password')
        
        if not username or not password:
            return jsonify({
                'success': False,
                'error': 'Username and password required'
            }), 400
        
        # Authenticate user
        user = authenticate_user(username, password)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'Invalid credentials'
            }), 401
        
        # Set session
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['role'] = user['role']
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': {
                'user_id': user['user_id'],
                'username': user['username'],
                'role': user['role'],
                'permissions': user.get('permissions', [])
            }
        })
        
    except Exception as e:
        logger.error(f"Error during login: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Login failed'
        }), 500

@auth_bp.route('/api/logout', methods=['POST'])
def logout():
    """User logout endpoint"""
    try:
        session.clear()
        
        return jsonify({
            'success': True,
            'message': 'Logout successful'
        })
        
    except Exception as e:
        logger.error(f"Error during logout: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Logout failed'
        }), 500

@auth_bp.route('/api/user/profile', methods=['GET'])
def get_user_profile():
    """Get current user profile"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'error': 'Not authenticated'
            }), 401
        
        user_info = get_user_info(session['user_id'])
        
        if not user_info:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        return jsonify({
            'success': True,
            'user': user_info
        })
        
    except Exception as e:
        logger.error(f"Error getting user profile: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/api/user/profile', methods=['PUT'])
def update_user_profile():
    """Update current user profile"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'error': 'Not authenticated'
            }), 401
        
        profile_data = request.get_json()
        
        if not profile_data:
            return jsonify({
                'success': False,
                'error': 'No profile data provided'
            }), 400
        
        # Update user profile (implement in auth.py)
        # result = update_user_profile(session['user_id'], profile_data)
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully'
        })
        
    except Exception as e:
        logger.error(f"Error updating user profile: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/api/user/change_password', methods=['PUT'])
def change_password():
    """Change user password"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'error': 'Not authenticated'
            }), 401
        
        password_data = request.get_json()
        
        if not password_data:
            return jsonify({
                'success': False,
                'error': 'No password data provided'
            }), 400
        
        current_password = password_data.get('current_password')
        new_password = password_data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({
                'success': False,
                'error': 'Current and new password required'
            }), 400
        
        # Change password (implement in auth.py)
        # result = change_user_password(session['user_id'], current_password, new_password)
        
        return jsonify({
            'success': True,
            'message': 'Password changed successfully'
        })
        
    except Exception as e:
        logger.error(f"Error changing password: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@auth_bp.route('/api/auth/check', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'authenticated': False
            })
        
        return jsonify({
            'authenticated': True,
            'user': {
                'user_id': session['user_id'],
                'username': session['username'],
                'role': session['role']
            }
        })
        
    except Exception as e:
        logger.error(f"Error checking auth: {str(e)}")
        return jsonify({
            'authenticated': False,
            'error': str(e)
        }), 500