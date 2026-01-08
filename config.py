"""
EduPredict Configuration Settings
Centralized configuration to remove hardcoded values
"""

import os
from datetime import timedelta

class Config:
    """Base configuration class"""
    
    # Application Settings
    APP_NAME = "EduPredict"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Server Settings
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Security Settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'edupredict-secret-key-2024-change-in-production')
    SESSION_TIMEOUT = timedelta(hours=int(os.getenv('SESSION_TIMEOUT_HOURS', 24)))
    
    # Database/Storage Settings
    DATA_DIR = os.getenv('DATA_DIR', '../data')
    MODELS_DIR = os.getenv('MODELS_DIR', '../models')
    LOGS_DIR = os.getenv('LOGS_DIR', '../logs')
    
    # File Paths
    SAMPLE_DATA_FILE = os.path.join(DATA_DIR, 'sample_student_data.csv')
    MASTER_DATASET_FILE = os.path.join(DATA_DIR, 'processed', 'master_dataset.csv')
    
    # ML Model Settings
    MODEL_TRAINING_SAMPLE_SIZE = int(os.getenv('MODEL_SAMPLE_SIZE', 100))
    MODEL_RANDOM_STATE = int(os.getenv('MODEL_RANDOM_STATE', 42))
    MODEL_TEST_SIZE = float(os.getenv('MODEL_TEST_SIZE', 0.2))
    
    # Performance Thresholds
    HIGH_PERFORMANCE_GPA = float(os.getenv('HIGH_PERFORMANCE_GPA', 3.5))
    MEDIUM_PERFORMANCE_GPA = float(os.getenv('MEDIUM_PERFORMANCE_GPA', 2.5))
    
    # Risk Thresholds
    HIGH_RISK_THRESHOLD = float(os.getenv('HIGH_RISK_THRESHOLD', 0.7))
    MEDIUM_RISK_THRESHOLD = float(os.getenv('MEDIUM_RISK_THRESHOLD', 0.4))
    LOW_ATTENDANCE_THRESHOLD = float(os.getenv('LOW_ATTENDANCE_THRESHOLD', 75.0))
    
    # Alert Settings
    ALERT_RETENTION_DAYS = int(os.getenv('ALERT_RETENTION_DAYS', 30))
    MAX_ALERTS_PER_STUDENT = int(os.getenv('MAX_ALERTS_PER_STUDENT', 10))
    
    # API Settings
    API_RATE_LIMIT = os.getenv('API_RATE_LIMIT', '100 per hour')
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', 30))
    
    # Pagination Settings
    DEFAULT_PAGE_SIZE = int(os.getenv('DEFAULT_PAGE_SIZE', 20))
    MAX_PAGE_SIZE = int(os.getenv('MAX_PAGE_SIZE', 100))
    
    # Logging Settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Default User Credentials (Change in production)
    DEFAULT_USERS = {
        'admin': {
            'password': os.getenv('ADMIN_PASSWORD', 'admin123'),
            'role': 'admin',
            'permissions': ['read', 'write', 'admin']
        },
        'teacher1': {
            'password': os.getenv('TEACHER_PASSWORD', 'teacher123'),
            'role': 'teacher',
            'permissions': ['read', 'write']
        },
        'analyst1': {
            'password': os.getenv('ANALYST_PASSWORD', 'analyst123'),
            'role': 'analyst',
            'permissions': ['read']
        }
    }
    
    # Feature Columns for ML Models
    PERFORMANCE_FEATURES = [
        'gpa', 'attendance_percentage', 'assignments_completed',
        'lms_login_frequency', 'study_hours_per_week', 'academic_score', 'engagement_score'
    ]
    
    DROPOUT_FEATURES = [
        'gpa', 'attendance_percentage', 'assignments_completed',
        'lms_login_frequency', 'academic_score', 'overall_risk_score'
    ]
    
    ANOMALY_FEATURES = [
        'gpa', 'attendance_percentage', 'lms_login_frequency',
        'study_hours_per_week', 'academic_score'
    ]
    
    # Required Student Fields
    REQUIRED_STUDENT_FIELDS = [
        'student_id', 'gpa', 'attendance_percentage'
    ]
    
    # Optional Student Fields with Defaults
    OPTIONAL_STUDENT_FIELDS = {
        'assignments_completed': 80.0,
        'lms_login_frequency': 5.0,
        'study_hours_per_week': 10.0,
        'previous_semester_gpa': 3.0
    }
    
    # Alert Types
    ALERT_TYPES = {
        'dropout_risk': 'Dropout Risk',
        'low_performance': 'Low Performance',
        'attendance_issue': 'Attendance Issue',
        'engagement_drop': 'Engagement Drop',
        'anomaly_detected': 'Anomaly Detected'
    }
    
    # Alert Severities
    ALERT_SEVERITIES = ['low', 'medium', 'high', 'critical']
    
    # Performance Categories
    PERFORMANCE_CATEGORIES = {
        'high': 'High Performance',
        'medium': 'Medium Performance', 
        'low': 'Low Performance'
    }
    
    # Risk Levels
    RISK_LEVELS = {
        'low': 'Low Risk',
        'medium': 'Medium Risk',
        'high': 'High Risk',
        'critical': 'Critical Risk'
    }

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'
    SECRET_KEY = os.getenv('SECRET_KEY')  # Must be set in production
    
    # Production security settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    MODEL_TRAINING_SAMPLE_SIZE = 20  # Smaller for testing

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Get configuration based on environment"""
    env = os.getenv('FLASK_ENV', 'default')
    return config.get(env, config['default'])