"""
EduPredict Flask Application - Updated with Configuration
Main application with organized API endpoints and configuration management
"""

import os
import sys
from flask import Flask, render_template, session, redirect, url_for
from flask_cors import CORS
import logging

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import configuration
from config import get_config

# Import API Blueprints
from api.students import students_bp
from api.predictions import predictions_bp
from api.dashboard import dashboard_bp
from api.alerts import alerts_bp
from api.auth import auth_bp

# Import utilities
from auth import require_auth

def create_app():
    """Application factory with configuration"""
    # Get configuration
    config = get_config()
    
    app = Flask(__name__, 
                template_folder='../frontend/templates',
                static_folder='../frontend/static')
    
    # Apply configuration
    app.config['SECRET_KEY'] = config.SECRET_KEY
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['DEBUG'] = config.DEBUG
    
    # Enable CORS
    CORS(app)
    
    # Setup logging
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format=config.LOG_FORMAT
    )
    
    # Create directories
    os.makedirs(config.DATA_DIR, exist_ok=True)
    os.makedirs(config.MODELS_DIR, exist_ok=True)
    os.makedirs(config.LOGS_DIR, exist_ok=True)
    
    # Register API Blueprints
    app.register_blueprint(students_bp)
    app.register_blueprint(predictions_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(auth_bp)
    
    # Web Routes
    @app.route('/')
    def index():
        """Main dashboard route"""
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return render_template('dashboard.html')
    
    @app.route('/login')
    def login():
        """Login page"""
        return render_template('login.html')
    
    @app.route('/dashboard')
    @require_auth
    def dashboard():
        """Dashboard page"""
        return render_template('dashboard.html')
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint"""
        return {
            'status': 'healthy',
            'service': config.APP_NAME,
            'version': config.APP_VERSION,
            'environment': os.getenv('FLASK_ENV', 'development')
        }
    
    # Configuration endpoint
    @app.route('/api/config')
    def get_config_info():
        """Get public configuration information"""
        return {
            'app_name': config.APP_NAME,
            'version': config.APP_VERSION,
            'environment': os.getenv('FLASK_ENV', 'development'),
            'features': {
                'performance_prediction': True,
                'dropout_prediction': True,
                'anomaly_detection': True,
                'alerts': True,
                'bulk_operations': True
            },
            'thresholds': {
                'high_performance_gpa': config.HIGH_PERFORMANCE_GPA,
                'medium_performance_gpa': config.MEDIUM_PERFORMANCE_GPA,
                'high_risk_threshold': config.HIGH_RISK_THRESHOLD,
                'medium_risk_threshold': config.MEDIUM_RISK_THRESHOLD
            }
        }
    
    # API Documentation endpoint
    @app.route('/api/docs')
    def api_docs():
        """API documentation"""
        endpoints = {
            'Authentication': {
                'POST /api/login': 'User login',
                'POST /api/logout': 'User logout',
                'GET /api/user/profile': 'Get user profile',
                'GET /api/auth/check': 'Check authentication status'
            },
            'Students': {
                'GET /api/student_list': 'Get all students',
                'GET /api/student/<id>': 'Get student details',
                'POST /api/student': 'Add new student',
                'PUT /api/student/<id>': 'Update student',
                'DELETE /api/student/<id>': 'Delete student',
                'POST /api/students/bulk': 'Bulk add students'
            },
            'Predictions': {
                'POST /api/predict/performance': 'Predict student performance',
                'POST /api/predict/dropout': 'Predict dropout risk',
                'POST /api/predict/anomaly': 'Detect anomalies',
                'POST /api/predict/comprehensive': 'All predictions for student',
                'POST /api/predict/batch': 'Batch predictions',
                'GET /api/models/status': 'Get models status'
            },
            'Dashboard': {
                'GET /api/dashboard_data': 'Get dashboard data',
                'GET /api/dashboard/summary': 'Get summary statistics',
                'GET /api/dashboard/charts': 'Get chart data',
                'GET /api/dashboard/at_risk': 'Get at-risk students',
                'GET /api/dashboard/recent_activity': 'Get recent activity'
            },
            'Alerts': {
                'GET /api/alerts': 'Get all alerts',
                'GET /api/alerts/<id>': 'Get alert details',
                'POST /api/alerts': 'Create new alert',
                'PUT /api/alerts/<id>/resolve': 'Resolve alert',
                'DELETE /api/alerts/<id>': 'Delete alert',
                'GET /api/alerts/student/<id>': 'Get student alerts'
            }
        }
        
        return {
            'service': config.APP_NAME,
            'version': config.APP_VERSION,
            'endpoints': endpoints,
            'base_url': f"http://{config.HOST}:{config.PORT}"
        }
    
    return app

# Create application instance
app = create_app()

if __name__ == '__main__':
    config = get_config()
    
    print(f"Starting {config.APP_NAME} v{config.APP_VERSION}...")
    print(f"Dashboard will be available at: http://{config.HOST}:{config.PORT}")
    print(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
    print(f"Debug mode: {config.DEBUG}")
    
    # Run the application
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )