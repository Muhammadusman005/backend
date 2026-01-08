"""
Alert System Module
Handles alert generation and notification management
"""

import json
import os
from datetime import datetime, timedelta
import logging

class AlertSystem:
    def __init__(self):
        self.alerts_dir = '../data/alerts'
        os.makedirs(self.alerts_dir, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Alert thresholds
        self.thresholds = {
            'high_dropout_risk': 0.7,
            'low_performance': 2.5,
            'poor_attendance': 70.0,
            'low_engagement': 3.0
        }
    
    def check_alerts(self, prediction_result, student_data):
        """Check if any alerts should be triggered"""
        alerts = []
        
        try:
            # Check dropout risk alert
            if 'dropout_probability' in prediction_result:
                if prediction_result['dropout_probability'] >= self.thresholds['high_dropout_risk']:
                    alerts.append(self._create_alert(
                        'high_dropout_risk',
                        f"High dropout risk detected: {prediction_result['dropout_probability']:.1%}",
                        'critical',
                        student_data
                    ))
            
            # Check performance alert
            if 'predicted_gpa' in prediction_result:
                if prediction_result['predicted_gpa'] <= self.thresholds['low_performance']:
                    alerts.append(self._create_alert(
                        'low_performance',
                        f"Low performance predicted: GPA {prediction_result['predicted_gpa']:.2f}",
                        'warning',
                        student_data
                    ))
            
            # Check attendance alert
            attendance = student_data.get('attendance_percentage', 100)
            if attendance <= self.thresholds['poor_attendance']:
                alerts.append(self._create_alert(
                    'poor_attendance',
                    f"Poor attendance: {attendance:.1f}%",
                    'warning',
                    student_data
                ))
            
            # Check engagement alert
            engagement = student_data.get('lms_login_frequency', 7)
            if engagement <= self.thresholds['low_engagement']:
                alerts.append(self._create_alert(
                    'low_engagement',
                    f"Low engagement: {engagement} logins per week",
                    'info',
                    student_data
                ))
            
            # Save alerts if any were generated
            if alerts:
                self._save_alerts(alerts)
            
            return alerts
            
        except Exception as e:
            self.logger.error(f"Error checking alerts: {str(e)}")
            return []
    
    def _create_alert(self, alert_type, message, severity, student_data):
        """Create an alert object"""
        return {
            'id': f"{alert_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'type': alert_type,
            'message': message,
            'severity': severity,
            'student_id': student_data.get('student_id', 'unknown'),
            'timestamp': datetime.now().isoformat(),
            'status': 'active',
            'recommendations': self._get_recommendations(alert_type)
        }
    
    def _get_recommendations(self, alert_type):
        """Get recommendations based on alert type"""
        recommendations = {
            'high_dropout_risk': [
                'Schedule immediate counseling session',
                'Assign academic mentor',
                'Review financial aid options',
                'Connect with student support services'
            ],
            'low_performance': [
                'Arrange tutoring sessions',
                'Review study habits',
                'Consider course load adjustment',
                'Meet with academic advisor'
            ],
            'poor_attendance': [
                'Contact student to understand barriers',
                'Review class schedule conflicts',
                'Provide attendance tracking tools',
                'Discuss attendance policy'
            ],
            'low_engagement': [
                'Encourage participation in study groups',
                'Provide LMS training',
                'Check technical access issues',
                'Increase interactive content'
            ]
        }
        
        return recommendations.get(alert_type, ['Contact academic advisor'])
    
    def _save_alerts(self, alerts):
        """Save alerts to file"""
        try:
            alerts_file = os.path.join(self.alerts_dir, 'active_alerts.json')
            
            # Load existing alerts
            existing_alerts = []
            if os.path.exists(alerts_file):
                with open(alerts_file, 'r') as f:
                    existing_alerts = json.load(f)
            
            # Add new alerts
            existing_alerts.extend(alerts)
            
            # Save updated alerts
            with open(alerts_file, 'w') as f:
                json.dump(existing_alerts, f, indent=2)
            
            self.logger.info(f"Saved {len(alerts)} new alerts")
            
        except Exception as e:
            self.logger.error(f"Error saving alerts: {str(e)}")
    
    def get_active_alerts(self):
        """Get all active alerts"""
        try:
            alerts_file = os.path.join(self.alerts_dir, 'active_alerts.json')
            
            if not os.path.exists(alerts_file):
                return []
            
            with open(alerts_file, 'r') as f:
                all_alerts = json.load(f)
            
            # Filter active alerts (last 7 days)
            cutoff_date = datetime.now() - timedelta(days=7)
            active_alerts = []
            
            for alert in all_alerts:
                alert_date = datetime.fromisoformat(alert['timestamp'])
                if alert_date >= cutoff_date and alert['status'] == 'active':
                    active_alerts.append(alert)
            
            # Sort by timestamp (newest first)
            active_alerts.sort(key=lambda x: x['timestamp'], reverse=True)
            
            return active_alerts
            
        except Exception as e:
            self.logger.error(f"Error getting active alerts: {str(e)}")
            return []
    
    def dismiss_alert(self, alert_id):
        """Dismiss an alert"""
        try:
            alerts_file = os.path.join(self.alerts_dir, 'active_alerts.json')
            
            if not os.path.exists(alerts_file):
                return False
            
            with open(alerts_file, 'r') as f:
                alerts = json.load(f)
            
            # Find and dismiss the alert
            for alert in alerts:
                if alert['id'] == alert_id:
                    alert['status'] = 'dismissed'
                    alert['dismissed_at'] = datetime.now().isoformat()
                    break
            
            # Save updated alerts
            with open(alerts_file, 'w') as f:
                json.dump(alerts, f, indent=2)
            
            self.logger.info(f"Alert {alert_id} dismissed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error dismissing alert: {str(e)}")
            return False
    
    def get_alert_summary(self):
        """Get summary of alerts by type and severity"""
        try:
            active_alerts = self.get_active_alerts()
            
            summary = {
                'total': len(active_alerts),
                'by_severity': {'critical': 0, 'warning': 0, 'info': 0},
                'by_type': {}
            }
            
            for alert in active_alerts:
                # Count by severity
                severity = alert.get('severity', 'info')
                summary['by_severity'][severity] += 1
                
                # Count by type
                alert_type = alert.get('type', 'unknown')
                summary['by_type'][alert_type] = summary['by_type'].get(alert_type, 0) + 1
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error getting alert summary: {str(e)}")
            return {'total': 0, 'by_severity': {'critical': 0, 'warning': 0, 'info': 0}, 'by_type': {}}