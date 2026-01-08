"""
Student Management API Endpoints
"""

from flask import Blueprint, request, jsonify
from auth import require_auth
from data_processor import DataProcessor
import logging

# Create Blueprint
students_bp = Blueprint('students', __name__)
logger = logging.getLogger(__name__)

# Initialize data processor
data_processor = DataProcessor()

@students_bp.route('/api/student_list', methods=['GET'])
@require_auth
def get_student_list():
    """Get list of all students with basic info"""
    try:
        students = data_processor.get_student_list()
        return jsonify({
            'success': True,
            'data': students,
            'count': len(students)
        })
    except Exception as e:
        logger.error(f"Error getting student list: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@students_bp.route('/api/student/<student_id>', methods=['GET'])
@require_auth
def get_student_details(student_id):
    """Get detailed information for a specific student"""
    try:
        student = data_processor.get_student_by_id(student_id)
        if not student:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404
            
        return jsonify({
            'success': True,
            'data': student
        })
    except Exception as e:
        logger.error(f"Error getting student {student_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@students_bp.route('/api/student', methods=['POST'])
@require_auth
def add_student():
    """Add a new student"""
    try:
        student_data = request.get_json()
        
        if not student_data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
            
        # Validate required fields
        required_fields = ['student_id', 'gpa', 'attendance_percentage']
        missing_fields = [field for field in required_fields if field not in student_data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Add student
        result = data_processor.add_student(student_data)
        
        return jsonify({
            'success': True,
            'message': 'Student added successfully',
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error adding student: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@students_bp.route('/api/student/<student_id>', methods=['PUT'])
@require_auth
def update_student(student_id):
    """Update student information"""
    try:
        student_data = request.get_json()
        
        if not student_data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Update student
        result = data_processor.update_student(student_id, student_data)
        
        if not result:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Student updated successfully',
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error updating student {student_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@students_bp.route('/api/student/<student_id>', methods=['DELETE'])
@require_auth
def delete_student(student_id):
    """Delete a student"""
    try:
        result = data_processor.delete_student(student_id)
        
        if not result:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Student deleted successfully'
        })
        
    except Exception as e:
        logger.error(f"Error deleting student {student_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@students_bp.route('/api/students/bulk', methods=['POST'])
@require_auth
def bulk_add_students():
    """Add multiple students at once"""
    try:
        students_data = request.get_json()
        
        if not students_data or not isinstance(students_data, list):
            return jsonify({
                'success': False,
                'error': 'Expected array of student objects'
            }), 400
        
        results = []
        errors = []
        
        for i, student_data in enumerate(students_data):
            try:
                result = data_processor.add_student(student_data)
                results.append(result)
            except Exception as e:
                errors.append(f"Row {i+1}: {str(e)}")
        
        return jsonify({
            'success': len(errors) == 0,
            'message': f'Processed {len(students_data)} students',
            'added': len(results),
            'errors': errors
        })
        
    except Exception as e:
        logger.error(f"Error in bulk add: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500