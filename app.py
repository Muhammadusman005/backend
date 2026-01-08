"""
EduPredict Flask Application
Main entry point for the education prediction system
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import os
import pandas as pd
import joblib
from datetime import datetime
import json

# Import custom modules
from auth import authenticate_user, require_auth, get_user_role
from data_processor import DataProcessor
from ml_models import PredictionEngine
from alerts import AlertSystem

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.secret_key = 'edupredict_secret_key_2024'
CORS(app)

# Initialize components
data_processor = DataProcessor()
prediction_engine = PredictionEngine()
alert_system = AlertSystem()

@app.route('/')
def index():
    """Main dashboard page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = get_user_role(session['user_id'])
    return render_template('dashboard.html', user_role=user_role)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User authentication"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = authenticate_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/upload_data', methods=['POST'])
@require_auth
def upload_data():
    """Upload and process student data"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        filename = f"uploaded_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        filepath = os.path.join('../data', filename)
        file.save(filepath)
        
        # Process the data
        result = data_processor.process_file(filepath)
        
        return jsonify({
            'message': 'Data uploaded and processed successfully',
            'records_processed': result['records_processed'],
            'file_path': filepath
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
@require_auth
def predict():
    """Generate predictions for student data"""
    try:
        data = request.json
        
        # Get prediction type
        prediction_type = data.get('type', 'performance')
        student_data = data.get('student_data', {})
        
        if prediction_type == 'performance':
            result = prediction_engine.predict_performance(student_data)
        elif prediction_type == 'dropout':
            result = prediction_engine.predict_dropout_risk(student_data)
        else:
            return jsonify({'error': 'Invalid prediction type'}), 400
        
        # Check for alerts
        alerts = alert_system.check_alerts(result, student_data)
        
        return jsonify({
            'prediction': result,
            'alerts': alerts,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard_data')
@require_auth
def dashboard_data():
    """Get dashboard statistics and visualizations"""
    try:
        # Load processed data
        stats = data_processor.get_dashboard_stats()
        
        return jsonify({
            'total_students': stats['total_students'],
            'high_risk_students': stats['high_risk_students'],
            'average_performance': stats['average_performance'],
            'attendance_trends': stats['attendance_trends'],
            'performance_distribution': stats['performance_distribution']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/student_list')
@require_auth
def student_list():
    """Get list of all students with basic info"""
    try:
        students = data_processor.get_student_list()
        return jsonify(students)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts')
@require_auth
def get_alerts():
    """Get current alerts"""
    try:
        alerts = alert_system.get_active_alerts()
        return jsonify(alerts)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Ensure required directories exist
    os.makedirs('../data', exist_ok=True)
    os.makedirs('../models', exist_ok=True)
    
    print("Starting EduPredict Application...")
    print("Dashboard will be available at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)