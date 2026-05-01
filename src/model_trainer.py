"""
Model Trainer - Train multiple models
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
import joblib
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


class ModelTrainer:
    """Train and manage multiple models"""
    
    def __init__(self):
        self.models = {}
        self.trained_models = {}
    
    def initialize_models(self):
        """Initialize all models"""
        self.models = {
            'logistic_regression': LogisticRegression(
                max_iter=1000,
                random_state=42,
                n_jobs=-1
            ),
            'random_forest': RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                n_jobs=-1,
                max_depth=15
            ),
            'xgboost': XGBClassifier(
                n_estimators=100,
                random_state=42,
                n_jobs=-1,
                max_depth=6,
                learning_rate=0.1,
                verbosity=0
            )
        }
    
    def train_models(self, X_train, y_train):
        """
        Train all models
        
        Args:
            X_train: Training features
            y_train: Training target
        
        Returns:
            Dictionary of trained models
        """
        self.initialize_models()
        
        for name, model in self.models.items():
            print(f"Training {name}...")
            try:
                model.fit(X_train, y_train)
                self.trained_models[name] = model
            except Exception as e:
                print(f"Error training {name}: {str(e)}")
        
        return self.trained_models
    
    def predict_all(self, X_test):
        """
        Make predictions with all trained models
        
        Args:
            X_test: Test features
        
        Returns:
            Dictionary of predictions for each model
        """
        predictions = {}
        probabilities = {}
        
        for name, model in self.trained_models.items():
            predictions[name] = model.predict(X_test)
            
            # Get probability for positive class
            if hasattr(model, 'predict_proba'):
                probs = model.predict_proba(X_test)
                probabilities[name] = probs[:, 1]
            else:
                probabilities[name] = model.predict(X_test)
        
        return predictions, probabilities
    
    def save_model(self, model_name, path="models/model.pkl"):
        """Save a single model"""
        if model_name not in self.trained_models:
            raise ValueError(f"Model '{model_name}' not found")
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.trained_models[model_name], path)
    
    def load_model(self, path="models/model.pkl"):
        """Load a single model"""
        if not Path(path).exists():
            raise FileNotFoundError(f"Model not found at {path}")
        
        return joblib.load(path)
    
    def get_model_feature_importance(self, model_name):
        """Get feature importance if available"""
        if model_name not in self.trained_models:
            return None
        
        model = self.trained_models[model_name]
        
        if hasattr(model, 'feature_importances_'):
            return model.feature_importances_
        elif hasattr(model, 'coef_'):
            return np.abs(model.coef_[0])
        else:
            return None
