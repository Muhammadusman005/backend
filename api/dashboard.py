"""
Dashboard Data API Endpoints
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from data_processor import DataProcessor
from ml_models import PredictionEngine
import logging

# Create Blueprint
dashboard_bp = Blueprint('dashboard', __name__)
logger = logging.getLogger(__name__)

# Initialize components
data_processor = DataProcessor()
prediction_engine = PredictionEngine()

@dashboard_bp.route('/api/dashboard_data', methods=['GET'])
@require_auth
def get_dashboard_data():
    """Get comprehensive dashboard data"""
    try:
        # Get basic statistics
        stats = data_processor.get_basic_statistics()
        
        # Get risk distribution
        risk_distribution = data_processor.get_risk_distribution()
        
        # Get performance trends
        performance_trends = data_processor.get_performance_trends()
        
        # Get recent alerts count
        alerts_count = len(data_processor.get_active_alerts())
        
        return jsonify({
            'success': True,
            'data': {
                'statistics': stats,
                'risk_distribution': risk_distribution,
                'performance_trends': performance_trends,
                'alerts_count': alerts_count,
                'last_updated': data_processor.get_last_update_time()
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/api/dashboard/summary', methods=['GET'])
@require_auth
def get_dashboard_summary():
    """Get dashboard summary statistics"""
    try:
        summary = {
            'total_students': data_processor.get_total_students(),
            'high_risk_students': data_processor.get_high_risk_count(),
            'average_gpa': data_processor.get_average_gpa(),
            'attendance_rate': data_processor.get_average_attendance(),
            'active_alerts': len(data_processor.get_active_alerts())
        }
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/api/dashboard/charts', methods=['GET'])
@require_auth
def get_chart_data():
    """Get data for dashboard charts"""
    try:
        chart_type = request.args.get('type', 'all')
        
        charts_data = {}
        
        if chart_type in ['all', 'gpa']:
            charts_data['gpa_distribution'] = data_processor.get_gpa_distribution()
        
        if chart_type in ['all', 'attendance']:
            charts_data['attendance_distribution'] = data_processor.get_attendance_distribution()
        
        if chart_type in ['all', 'risk']:
            charts_data['risk_levels'] = data_processor.get_risk_distribution()
        
        if chart_type in ['all', 'performance']:
            charts_data['performance_trends'] = data_processor.get_performance_trends()
        
        return jsonify({
            'success': True,
            'charts': charts_data
        })
        
    except Exception as e:
        logger.error(f"Error getting chart data: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/api/dashboard/at_risk', methods=['GET'])
@require_auth
def get_at_risk_students():
    """Get list of at-risk students"""
    try:
        risk_level = request.args.get('level', 'all')  # all, high, medium, low
        limit = request.args.get('limit', 10, type=int)
        
        at_risk_students = data_processor.get_at_risk_students(
            risk_level=risk_level,
            limit=limit
        )
        
        return jsonify({
            'success': True,
            'at_risk_students': at_risk_students,
            'count': len(at_risk_students),
            'risk_level_filter': risk_level
        })
        
    except Exception as e:
        logger.error(f"Error getting at-risk students: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/api/dashboard/recent_activity', methods=['GET'])
@require_auth
def get_recent_activity():
    """Get recent system activity"""
    try:
        limit = request.args.get('limit', 20, type=int)
        
        recent_activity = data_processor.get_recent_activity(limit=limit)
        
        return jsonify({
            'success': True,
            'recent_activity': recent_activity,
            'count': len(recent_activity)
        })
        
    except Exception as e:
        logger.error(f"Error getting recent activity: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@dashboard_bp.route('/api/dashboard/performance_metrics', methods=['GET'])
@require_auth
def get_performance_metrics():
    """Get system performance metrics"""
    try:
        metrics = {
            'model_accuracy': prediction_engine.get_model_accuracy(),
            'prediction_count_today': data_processor.get_predictions_count_today(),
            'data_quality_score': data_processor.get_data_quality_score(),
            'system_health': {
                'models_loaded': prediction_engine.are_models_loaded(),
                'data_processed': data_processor.is_data_processed(),
                'last_training': prediction_engine.get_last_training_time()
            }
        }
        
        return jsonify({
            'success': True,
            'performance_metrics': metrics
        })
        
    except Exception as e:
        logger.error(f"Error getting performance metrics: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500