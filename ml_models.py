"""
Machine Learning Models Module
Handles model training, prediction, and evaluation
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report
import logging
from datetime import datetime
from config import get_config

class PredictionEngine:
    def __init__(self):
        self.config = get_config()
        self.models_dir = self.config.MODELS_DIR
        self.data_dir = os.path.join(self.config.DATA_DIR, 'processed')
        
        # Create directories if they don't exist
        os.makedirs(self.models_dir, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(level=getattr(logging, self.config.LOG_LEVEL))
        self.logger = logging.getLogger(__name__)
        
        # Model storage
        self.models = {}
        self.scalers = {}
        
        # Load existing models
        self.load_models()
    
    def train_all_models(self):
        """Train all ML models"""
        try:
            # Load data
            data = self.load_training_data()
            if data is None or len(data) < 10:
                self.logger.warning("Insufficient data for training. Creating sample data.")
                data = self.create_sample_data()
            
            # Train individual models
            self.train_performance_model(data)
            self.train_dropout_model(data)
            self.train_anomaly_model(data)
            
            # Save all models
            self.save_models()
            
            self.logger.info("All models trained successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error training models: {str(e)}")
            return False
    
    def load_training_data(self):
        """Load processed data for training"""
        master_file = os.path.join(self.data_dir, 'master_dataset.csv')
        
        if os.path.exists(master_file):
            try:
                df = pd.read_csv(master_file)
                self.logger.info(f"Loaded {len(df)} records for training")
                return df
            except Exception as e:
                self.logger.error(f"Error loading training data: {str(e)}")
        
        return None
    
    def create_sample_data(self, n_samples=100):
        """Create sample data for demonstration"""
        np.random.seed(42)
        
        data = {
            'student_id': range(1, n_samples + 1),
            'gpa': np.random.normal(3.0, 0.8, n_samples).clip(0, 4),
            'attendance_percentage': np.random.normal(85, 15, n_samples).clip(0, 100),
            'assignments_completed': np.random.normal(80, 20, n_samples).clip(0, 100),
            'lms_login_frequency': np.random.poisson(5, n_samples),
            'study_hours_per_week': np.random.normal(12, 5, n_samples).clip(0, 40),
            'previous_semester_gpa': np.random.normal(2.8, 0.8, n_samples).clip(0, 4)
        }
        
        df = pd.DataFrame(data)
        
        # Add engineered features
        df['academic_score'] = (
            df['gpa'] / 4 * 0.4 + 
            df['assignments_completed'] / 100 * 0.3 + 
            df['attendance_percentage'] / 100 * 0.3
        )
        
        df['engagement_score'] = (
            df['lms_login_frequency'] / 7 * 0.5 + 
            df['study_hours_per_week'] / 20 * 0.5
        )
        
        # Risk indicators
        df['attendance_risk'] = (df['attendance_percentage'] < 75).astype(int)
        df['gpa_risk'] = (df['gpa'] < 2.5).astype(int)
        df['engagement_risk'] = (df['lms_login_frequency'] < 3).astype(int)
        df['overall_risk_score'] = df['attendance_risk'] + df['gpa_risk'] + df['engagement_risk']
        
        # Target variables
        df['next_semester_gpa'] = df['gpa'] + np.random.normal(0, 0.3, n_samples)
        df['dropout_risk'] = (df['overall_risk_score'] >= 2).astype(int)
        
        self.logger.info(f"Created sample dataset with {len(df)} records")
        return df
    
    def train_performance_model(self, data):
        """Train performance prediction model (Linear Regression)"""
        try:
            # Features for performance prediction
            feature_columns = [
                'gpa', 'attendance_percentage', 'assignments_completed',
                'lms_login_frequency', 'study_hours_per_week', 'academic_score', 'engagement_score'
            ]
            
            # Ensure all features exist
            available_features = [col for col in feature_columns if col in data.columns]
            
            if len(available_features) < 3:
                raise ValueError("Insufficient features for performance model")
            
            X = data[available_features]
            
            # Create target if it doesn't exist
            if 'next_semester_gpa' not in data.columns:
                # Predict current GPA with some noise as a proxy
                y = data['gpa'] + np.random.normal(0, 0.2, len(data))
            else:
                y = data['next_semester_gpa']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Train model
            model = LinearRegression()
            model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = model.predict(X_test_scaled)
            mse = mean_squared_error(y_test, y_pred)
            
            # Store model and scaler
            self.models['performance'] = model
            self.scalers['performance'] = scaler
            
            self.logger.info(f"Performance model trained. MSE: {mse:.4f}")
            
        except Exception as e:
            self.logger.error(f"Error training performance model: {str(e)}")
    
    def train_dropout_model(self, data):
        """Train dropout prediction model (Logistic Regression)"""
        try:
            # Features for dropout prediction
            feature_columns = [
                'gpa', 'attendance_percentage', 'assignments_completed',
                'lms_login_frequency', 'overall_risk_score', 'academic_score'
            ]
            
            available_features = [col for col in feature_columns if col in data.columns]
            
            if len(available_features) < 3:
                raise ValueError("Insufficient features for dropout model")
            
            X = data[available_features]
            
            # Create target if it doesn't exist
            if 'dropout_risk' not in data.columns:
                # Create dropout risk based on risk factors
                y = (data['overall_risk_score'] >= 2).astype(int) if 'overall_risk_score' in data.columns else (data['gpa'] < 2.5).astype(int)
            else:
                y = data['dropout_risk']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Train model
            model = LogisticRegression(random_state=42)
            model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Store model and scaler
            self.models['dropout'] = model
            self.scalers['dropout'] = scaler
            
            self.logger.info(f"Dropout model trained. Accuracy: {accuracy:.4f}")
            
        except Exception as e:
            self.logger.error(f"Error training dropout model: {str(e)}")
    
    def train_anomaly_model(self, data):
        """Train anomaly detection model (Isolation Forest)"""
        try:
            # Features for anomaly detection
            feature_columns = [
                'gpa', 'attendance_percentage', 'lms_login_frequency',
                'study_hours_per_week', 'academic_score'
            ]
            
            available_features = [col for col in feature_columns if col in data.columns]
            
            if len(available_features) < 3:
                raise ValueError("Insufficient features for anomaly model")
            
            X = data[available_features]
            
            # Scale features
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Train model
            model = IsolationForest(contamination=0.1, random_state=42)
            model.fit(X_scaled)
            
            # Store model and scaler
            self.models['anomaly'] = model
            self.scalers['anomaly'] = scaler
            
            self.logger.info("Anomaly detection model trained")
            
        except Exception as e:
            self.logger.error(f"Error training anomaly model: {str(e)}")
    
    def predict_performance(self, student_data):
        """Predict student performance"""
        try:
            if 'performance' not in self.models:
                return {'error': 'Performance model not available'}
            
            # Prepare features
            features = self._prepare_features(student_data, 'performance')
            
            if features is None:
                return {'error': 'Invalid input data'}
            
            # Scale features
            features_scaled = self.scalers['performance'].transform([features])
            
            # Make prediction
            prediction = self.models['performance'].predict(features_scaled)[0]
            
            # Convert to interpretable format
            performance_level = 'High' if prediction >= 3.5 else 'Medium' if prediction >= 2.5 else 'Low'
            
            return {
                'predicted_gpa': round(float(prediction), 2),
                'performance_level': performance_level,
                'confidence': 0.85  # In real scenario, calculate actual confidence
            }
            
        except Exception as e:
            self.logger.error(f"Error predicting performance: {str(e)}")
            return {'error': str(e)}
    
    def predict_dropout_risk(self, student_data):
        """Predict dropout risk"""
        try:
            if 'dropout' not in self.models:
                return {'error': 'Dropout model not available'}
            
            # Prepare features
            features = self._prepare_features(student_data, 'dropout')
            
            if features is None:
                return {'error': 'Invalid input data'}
            
            # Scale features
            features_scaled = self.scalers['dropout'].transform([features])
            
            # Make prediction
            risk_prob = self.models['dropout'].predict_proba(features_scaled)[0][1]
            risk_level = 'High' if risk_prob >= 0.7 else 'Medium' if risk_prob >= 0.4 else 'Low'
            
            return {
                'dropout_probability': round(float(risk_prob), 3),
                'risk_level': risk_level,
                'recommendation': self._get_risk_recommendation(risk_level)
            }
            
        except Exception as e:
            self.logger.error(f"Error predicting dropout risk: {str(e)}")
            return {'error': str(e)}
    
    def _prepare_features(self, student_data, model_type):
        """Prepare features for prediction"""
        try:
            # Default values for missing features
            defaults = {
                'gpa': 3.0,
                'attendance_percentage': 85.0,
                'assignments_completed': 80.0,
                'lms_login_frequency': 5.0,
                'study_hours_per_week': 10.0,
                'academic_score': 0.75,
                'engagement_score': 0.5,
                'overall_risk_score': 1
            }
            
            # Get required features for the model
            if model_type == 'performance':
                required_features = ['gpa', 'attendance_percentage', 'assignments_completed', 
                                   'lms_login_frequency', 'study_hours_per_week', 'academic_score', 'engagement_score']
            elif model_type == 'dropout':
                required_features = ['gpa', 'attendance_percentage', 'assignments_completed',
                                   'lms_login_frequency', 'overall_risk_score', 'academic_score']
            else:
                required_features = ['gpa', 'attendance_percentage', 'lms_login_frequency',
                                   'study_hours_per_week', 'academic_score']
            
            # Build feature vector
            features = []
            for feature in required_features:
                value = student_data.get(feature, defaults.get(feature, 0))
                features.append(float(value))
            
            return features
            
        except Exception as e:
            self.logger.error(f"Error preparing features: {str(e)}")
            return None
    
    def _get_risk_recommendation(self, risk_level):
        """Get recommendation based on risk level"""
        recommendations = {
            'High': 'Immediate intervention required. Schedule counseling session and academic support.',
            'Medium': 'Monitor closely. Consider additional tutoring or study groups.',
            'Low': 'Student is performing well. Continue current support level.'
        }
        return recommendations.get(risk_level, 'No recommendation available')
    
    def save_models(self):
        """Save all trained models"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            for model_name, model in self.models.items():
                model_file = os.path.join(self.models_dir, f'{model_name}_model_{timestamp}.joblib')
                joblib.dump(model, model_file)
                
                # Also save as latest
                latest_file = os.path.join(self.models_dir, f'{model_name}_model_latest.joblib')
                joblib.dump(model, latest_file)
            
            for scaler_name, scaler in self.scalers.items():
                scaler_file = os.path.join(self.models_dir, f'{scaler_name}_scaler_{timestamp}.joblib')
                joblib.dump(scaler, scaler_file)
                
                # Also save as latest
                latest_file = os.path.join(self.models_dir, f'{scaler_name}_scaler_latest.joblib')
                joblib.dump(scaler, latest_file)
            
            self.logger.info("All models saved successfully")
            
        except Exception as e:
            self.logger.error(f"Error saving models: {str(e)}")
    
    def load_models(self):
        """Load existing models"""
        try:
            model_types = ['performance', 'dropout', 'anomaly']
            
            for model_type in model_types:
                model_file = os.path.join(self.models_dir, f'{model_type}_model_latest.joblib')
                scaler_file = os.path.join(self.models_dir, f'{model_type}_scaler_latest.joblib')
                
                if os.path.exists(model_file) and os.path.exists(scaler_file):
                    self.models[model_type] = joblib.load(model_file)
                    self.scalers[model_type] = joblib.load(scaler_file)
                    self.logger.info(f"Loaded {model_type} model")
            
            if not self.models:
                self.logger.info("No existing models found. Training new models...")
                self.train_all_models()
                
        except Exception as e:
            self.logger.error(f"Error loading models: {str(e)}")
            # Train new models if loading fails
            self.train_all_models()