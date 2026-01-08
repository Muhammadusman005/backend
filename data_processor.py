"""
Data Processing Module
Handles data ingestion, cleaning, and feature engineering
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime
import logging
from config import get_config

class DataProcessor:
    def __init__(self):
        self.config = get_config()
        self.data_dir = self.config.DATA_DIR
        self.processed_dir = os.path.join(self.data_dir, 'processed')
        self.raw_dir = os.path.join(self.data_dir, 'raw')
        
        # Create directories if they don't exist
        os.makedirs(self.processed_dir, exist_ok=True)
        os.makedirs(self.raw_dir, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=getattr(logging, self.config.LOG_LEVEL))
        self.logger = logging.getLogger(__name__)
    
    def process_file(self, filepath):
        """Process uploaded data file"""
        try:
            # Read the file
            if filepath.endswith('.csv'):
                df = pd.read_csv(filepath)
            elif filepath.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(filepath)
            else:
                raise ValueError("Unsupported file format. Use CSV or Excel files.")
            
            self.logger.info(f"Loaded {len(df)} records from {filepath}")
            
            # Clean and process the data
            df_cleaned = self.clean_data(df)
            df_features = self.engineer_features(df_cleaned)
            
            # Save processed data
            processed_filename = f"processed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            processed_path = os.path.join(self.processed_dir, processed_filename)
            df_features.to_csv(processed_path, index=False)
            
            # Update master dataset
            self.update_master_dataset(df_features)
            
            return {
                'records_processed': len(df_features),
                'processed_file': processed_path,
                'columns': list(df_features.columns)
            }
            
        except Exception as e:
            self.logger.error(f"Error processing file {filepath}: {str(e)}")
            raise
    
    def clean_data(self, df):
        """Clean the raw data"""
        df_clean = df.copy()
        
        # Standardize column names
        df_clean.columns = [col.lower().replace(' ', '_').replace('-', '_') for col in df_clean.columns]
        
        # Handle missing values
        numeric_columns = df_clean.select_dtypes(include=[np.number]).columns
        categorical_columns = df_clean.select_dtypes(include=['object']).columns
        
        # Fill numeric missing values with median
        for col in numeric_columns:
            df_clean[col].fillna(df_clean[col].median(), inplace=True)
        
        # Fill categorical missing values with mode
        for col in categorical_columns:
            df_clean[col].fillna(df_clean[col].mode()[0] if not df_clean[col].mode().empty else 'Unknown', inplace=True)
        
        # Remove duplicates
        df_clean.drop_duplicates(inplace=True)
        
        # Basic data validation
        if 'student_id' not in df_clean.columns:
            df_clean['student_id'] = range(1, len(df_clean) + 1)
        
        self.logger.info(f"Data cleaned: {len(df_clean)} records remaining")
        return df_clean
    
    def engineer_features(self, df):
        """Create features for ML models"""
        df_features = df.copy()
        
        # Ensure required columns exist with defaults
        required_columns = {
            'attendance_percentage': 85.0,
            'gpa': 3.0,
            'assignments_completed': 80.0,
            'lms_login_frequency': 5.0,
            'study_hours_per_week': 10.0,
            'previous_semester_gpa': 3.0
        }
        
        for col, default_val in required_columns.items():
            if col not in df_features.columns:
                df_features[col] = default_val
        
        # Feature Engineering
        
        # 1. Academic Performance Score
        df_features['academic_score'] = (
            df_features['gpa'] * 0.4 + 
            df_features['assignments_completed'] / 100 * 0.3 + 
            df_features['attendance_percentage'] / 100 * 0.3
        )
        
        # 2. Engagement Score
        df_features['engagement_score'] = (
            df_features['lms_login_frequency'] / 7 * 0.5 + 
            df_features['study_hours_per_week'] / 20 * 0.5
        )
        
        # 3. Risk Indicators
        df_features['attendance_risk'] = (df_features['attendance_percentage'] < 75).astype(int)
        df_features['gpa_risk'] = (df_features['gpa'] < 2.5).astype(int)
        df_features['engagement_risk'] = (df_features['lms_login_frequency'] < 3).astype(int)
        
        # 4. Trend Analysis (if previous data exists)
        if 'previous_semester_gpa' in df_features.columns:
            df_features['gpa_trend'] = df_features['gpa'] - df_features['previous_semester_gpa']
            df_features['declining_performance'] = (df_features['gpa_trend'] < -0.5).astype(int)
        
        # 5. Overall Risk Score
        risk_columns = ['attendance_risk', 'gpa_risk', 'engagement_risk']
        if 'declining_performance' in df_features.columns:
            risk_columns.append('declining_performance')
        
        df_features['overall_risk_score'] = df_features[risk_columns].sum(axis=1)
        
        # 6. Performance Category
        df_features['performance_category'] = pd.cut(
            df_features['academic_score'],
            bins=[0, 0.6, 0.8, 1.0],
            labels=['Low', 'Medium', 'High']
        )
        
        self.logger.info(f"Feature engineering completed: {len(df_features.columns)} features created")
        return df_features
    
    def update_master_dataset(self, new_data):
        """Update the master dataset with new data"""
        master_file = os.path.join(self.processed_dir, 'master_dataset.csv')
        
        if os.path.exists(master_file):
            # Load existing data
            existing_data = pd.read_csv(master_file)
            
            # Combine with new data
            combined_data = pd.concat([existing_data, new_data], ignore_index=True)
            
            # Remove duplicates based on student_id if it exists
            if 'student_id' in combined_data.columns:
                combined_data.drop_duplicates(subset=['student_id'], keep='last', inplace=True)
        else:
            combined_data = new_data
        
        # Save updated master dataset
        combined_data.to_csv(master_file, index=False)
        self.logger.info(f"Master dataset updated: {len(combined_data)} total records")
    
    def get_dashboard_stats(self):
        """Get statistics for dashboard"""
        master_file = os.path.join(self.processed_dir, 'master_dataset.csv')
        
        if not os.path.exists(master_file):
            return self._get_default_stats()
        
        try:
            df = pd.read_csv(master_file)
            
            stats = {
                'total_students': len(df),
                'high_risk_students': len(df[df['overall_risk_score'] >= 2]) if 'overall_risk_score' in df.columns else 0,
                'average_performance': float(df['academic_score'].mean()) if 'academic_score' in df.columns else 0.75,
                'attendance_trends': self._get_attendance_trends(df),
                'performance_distribution': self._get_performance_distribution(df)
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting dashboard stats: {str(e)}")
            return self._get_default_stats()
    
    def _get_default_stats(self):
        """Return default stats when no data is available"""
        return {
            'total_students': 0,
            'high_risk_students': 0,
            'average_performance': 0,
            'attendance_trends': [],
            'performance_distribution': {'Low': 0, 'Medium': 0, 'High': 0}
        }
    
    def _get_attendance_trends(self, df):
        """Calculate attendance trends"""
        if 'attendance_percentage' not in df.columns:
            return []
        
        # Simple trend calculation (in real scenario, use time-series data)
        attendance_ranges = [
            ('90-100%', len(df[df['attendance_percentage'] >= 90])),
            ('80-89%', len(df[(df['attendance_percentage'] >= 80) & (df['attendance_percentage'] < 90)])),
            ('70-79%', len(df[(df['attendance_percentage'] >= 70) & (df['attendance_percentage'] < 80)])),
            ('Below 70%', len(df[df['attendance_percentage'] < 70]))
        ]
        
        return [{'range': r[0], 'count': r[1]} for r in attendance_ranges]
    
    def _get_performance_distribution(self, df):
        """Get performance distribution"""
        if 'performance_category' not in df.columns:
            return {'Low': 0, 'Medium': 0, 'High': 0}
        
        distribution = df['performance_category'].value_counts().to_dict()
        
        # Ensure all categories are present
        for category in ['Low', 'Medium', 'High']:
            if category not in distribution:
                distribution[category] = 0
        
        return distribution
    
    def get_student_list(self):
        """Get list of all students"""
        master_file = os.path.join(self.processed_dir, 'master_dataset.csv')
        
        if not os.path.exists(master_file):
            return []
        
        try:
            df = pd.read_csv(master_file)
            
            # Select relevant columns for student list
            columns_to_include = ['student_id', 'gpa', 'attendance_percentage', 'overall_risk_score', 'performance_category']
            available_columns = [col for col in columns_to_include if col in df.columns]
            
            if not available_columns:
                return []
            
            student_list = df[available_columns].to_dict('records')
            return student_list
            
        except Exception as e:
            self.logger.error(f"Error getting student list: {str(e)}")
            return []