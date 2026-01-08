"""
Model Training Script
Run this script to train all ML models
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ml_models import PredictionEngine
import logging

def main():
    """Train all ML models"""
    print("=" * 50)
    print("EduPredict Model Training")
    print("=" * 50)
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize prediction engine
    print("Initializing Prediction Engine...")
    engine = PredictionEngine()
    
    # Train all models
    print("Training all models...")
    success = engine.train_all_models()
    
    if success:
        print("\nAll models trained successfully!")
        print("Models saved to:", engine.models_dir)
        
        # Test predictions
        print("\nTesting predictions...")
        test_student_data = {
            'student_id': 'TEST001',
            'gpa': 3.2,
            'attendance_percentage': 85.0,
            'assignments_completed': 90.0,
            'lms_login_frequency': 6.0,
            'study_hours_per_week': 12.0
        }
        
        # Test performance prediction
        perf_result = engine.predict_performance(test_student_data)
        print(f"Performance Prediction: {perf_result}")
        
        # Test dropout prediction
        dropout_result = engine.predict_dropout_risk(test_student_data)
        print(f"Dropout Risk Prediction: {dropout_result}")
        
        print("\nModel training completed successfully!")
        
    else:
        print("\nModel training failed!")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())