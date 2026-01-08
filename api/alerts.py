"""
Alerts Management API Endpoints
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from alerts import AlertManager
import logging

# Create Blueprint
alerts_bp = Blueprint('alerts', __name__)
logger = logging.getLogger(__name__)

# Initialize alert manager
alert_manager = AlertManager()

@alerts_bp.route('/api/alerts', methods=['GET'])
@require_auth
def get_alerts():
    """Get all active alerts"""
    try:
        status = request.args.get('status', 'active')  # active, resolved, all
        limit = request.args.get('limit', 50, type=int)
        
        alerts = alert_manager.get_alerts(status=status, limit=limit)
        
        return jsonify({
            'success': True,
            'alerts': alerts,
            'count': len(alerts),
            'status_filter': status
        })
        
    except Exception as e:
        logger.error(f"Error getting alerts: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/<alert_id>', methods=['GET'])
@require_auth
def get_alert_details(alert_id):
    """Get detailed information for a specific alert"""
    try:
        alert = alert_manager.get_alert_by_id(alert_id)
        
        if not alert:
            return jsonify({
                'success': False,
                'error': 'Alert not found'
            }), 404
        
        return jsonify({
            'success': True,
            'alert': alert
        })
        
    except Exception as e:
        logger.error(f"Error getting alert {alert_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts', methods=['POST'])
@require_auth
def create_alert():
    """Create a new alert"""
    try:
        alert_data = request.get_json()
        
        if not alert_data:
            return jsonify({
                'success': False,
                'error': 'No alert data provided'
            }), 400
        
        # Validate required fields
        required_fields = ['student_id', 'alert_type', 'message']
        missing_fields = [field for field in required_fields if field not in alert_data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Create alert
        alert_id = alert_manager.create_alert(alert_data)
        
        return jsonify({
            'success': True,
            'message': 'Alert created successfully',
            'alert_id': alert_id
        })
        
    except Exception as e:
        logger.error(f"Error creating alert: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/<alert_id>/resolve', methods=['PUT'])
@require_auth
def resolve_alert(alert_id):
    """Mark an alert as resolved"""
    try:
        resolution_data = request.get_json() or {}
        
        result = alert_manager.resolve_alert(
            alert_id, 
            resolution_data.get('resolution_note', '')
        )
        
        if not result:
            return jsonify({
                'success': False,
                'error': 'Alert not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Alert resolved successfully'
        })
        
    except Exception as e:
        logger.error(f"Error resolving alert {alert_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/<alert_id>', methods=['DELETE'])
@require_auth
def delete_alert(alert_id):
    """Delete an alert"""
    try:
        result = alert_manager.delete_alert(alert_id)
        
        if not result:
            return jsonify({
                'success': False,
                'error': 'Alert not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Alert deleted successfully'
        })
        
    except Exception as e:
        logger.error(f"Error deleting alert {alert_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/student/<student_id>', methods=['GET'])
@require_auth
def get_student_alerts(student_id):
    """Get all alerts for a specific student"""
    try:
        alerts = alert_manager.get_student_alerts(student_id)
        
        return jsonify({
            'success': True,
            'student_id': student_id,
            'alerts': alerts,
            'count': len(alerts)
        })
        
    except Exception as e:
        logger.error(f"Error getting alerts for student {student_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/summary', methods=['GET'])
@require_auth
def get_alerts_summary():
    """Get alerts summary statistics"""
    try:
        summary = alert_manager.get_alerts_summary()
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting alerts summary: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/settings', methods=['GET'])
@require_auth
def get_alert_settings():
    """Get alert configuration settings"""
    try:
        settings = alert_manager.get_alert_settings()
        
        return jsonify({
            'success': True,
            'settings': settings
        })
        
    except Exception as e:
        logger.error(f"Error getting alert settings: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@alerts_bp.route('/api/alerts/settings', methods=['PUT'])
@require_auth
def update_alert_settings():
    """Update alert configuration settings"""
    try:
        settings_data = request.get_json()
        
        if not settings_data:
            return jsonify({
                'success': False,
                'error': 'No settings data provided'
            }), 400
        
        result = alert_manager.update_alert_settings(settings_data)
        
        return jsonify({
            'success': True,
            'message': 'Alert settings updated successfully',
            'settings': result
        })
        
    except Exception as e:
        logger.error(f"Error updating alert settings: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500