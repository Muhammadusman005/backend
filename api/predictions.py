"""
ML Predictions API Endpoints
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from ml_models import PredictionEngine
import logging

# Create Blueprint
predictions_bp = Blueprint('predictions', __name__)
logger = logging.getLogger(__name__)

# Initialize prediction engine
prediction_engine = PredictionEngine()

@predictions_bp.route('/api/predict/performance', methods=['POST'])
@require_auth
def predict_performance():
    """Predict student performance (GPA)"""
    try:
        student_data = request.get_json()
        
        if not student_data:
            return jsonify({
                'success': False,
                'error': 'No student data provided'
            }), 400
        
        # Make prediction
        result = prediction_engine.predict_performance(student_data)
        
        if 'error' in result:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'prediction_type': 'performance',
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error predicting performance: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/api/predict/dropout', methods=['POST'])
@require_auth
def predict_dropout_risk():
    """Predict student dropout risk"""
    try:
        student_data = request.get_json()
        
        if not student_data:
            return jsonify({
                'success': False,
                'error': 'No student data provided'
            }), 400
        
        # Make prediction
        result = prediction_engine.predict_dropout_risk(student_data)
        
        if 'error' in result:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'prediction_type': 'dropout_risk',
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error predicting dropout risk: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/api/predict/anomaly', methods=['POST'])
@require_auth
def detect_anomaly():
    """Detect anomalies in student behavior"""
    try:
        student_data = request.get_json()
        
        if not student_data:
            return jsonify({
                'success': False,
                'error': 'No student data provided'
            }), 400
        
        # Detect anomaly
        result = prediction_engine.detect_anomaly(student_data)
        
        if 'error' in result:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'prediction_type': 'anomaly_detection',
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error detecting anomaly: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/api/predict/comprehensive', methods=['POST'])
@require_auth
def comprehensive_prediction():
    """Get all predictions for a student"""
    try:
        student_data = request.get_json()
        
        if not student_data:
            return jsonify({
                'success': False,
                'error': 'No student data provided'
            }), 400
        
        # Get all predictions
        performance = prediction_engine.predict_performance(student_data)
        dropout = prediction_engine.predict_dropout_risk(student_data)
        anomaly = prediction_engine.detect_anomaly(student_data)
        
        return jsonify({
            'success': True,
            'student_id': student_data.get('student_id', 'Unknown'),
            'predictions': {
                'performance': performance,
                'dropout_risk': dropout,
                'anomaly_detection': anomaly
            },
            'timestamp': prediction_engine.get_timestamp()
        })
        
    except Exception as e:
        logger.error(f"Error in comprehensive prediction: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/api/predict/batch', methods=['POST'])
@require_auth
def batch_predictions():
    """Get predictions for multiple students"""
    try:
        students_data = request.get_json()
        
        if not students_data or not isinstance(students_data, list):
            return jsonify({
                'success': False,
                'error': 'Expected array of student objects'
            }), 400
        
        prediction_type = request.args.get('type', 'comprehensive')
        results = []
        
        for student_data in students_data:
            try:
                if prediction_type == 'performance':
                    result = prediction_engine.predict_performance(student_data)
                elif prediction_type == 'dropout':
                    result = prediction_engine.predict_dropout_risk(student_data)
                elif prediction_type == 'anomaly':
                    result = prediction_engine.detect_anomaly(student_data)
                else:  # comprehensive
                    result = {
                        'performance': prediction_engine.predict_performance(student_data),
                        'dropout_risk': prediction_engine.predict_dropout_risk(student_data),
                        'anomaly_detection': prediction_engine.detect_anomaly(student_data)
                    }
                
                results.append({
                    'student_id': student_data.get('student_id', 'Unknown'),
                    'predictions': result
                })
                
            except Exception as e:
                results.append({
                    'student_id': student_data.get('student_id', 'Unknown'),
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'prediction_type': prediction_type,
            'results': results,
            'total_processed': len(results)
        })
        
    except Exception as e:
        logger.error(f"Error in batch predictions: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/api/models/status', methods=['GET'])
@require_auth
def get_models_status():
    """Get status of ML models"""
    try:
        status = prediction_engine.get_models_status()
        
        return jsonify({
            'success': True,
            'models_status': status
        })
        
    except Exception as e:
        logger.error(f"Error getting models status: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500