"""
Predictor - Load model and make predictions
"""
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from .utils import align_features, load_schema
from .preprocess import Preprocessor


class Predictor:
    """Load trained model and make predictions"""
    
    def __init__(self, model_path="models/model.pkl", scaler_path="models/scaler.pkl", 
                 schema_path="models/schema.json"):
        self.model = None
        self.scaler = None
        self.schema = None
        self.preprocessor = Preprocessor()
        
        self._load_artifacts(model_path, scaler_path, schema_path)
    
    def _load_artifacts(self, model_path, scaler_path, schema_path):
        """Load model, scaler, and schema"""
        # Load model
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
        self.model = joblib.load(model_path)
        
        # Load scaler
        if not Path(scaler_path).exists():
            raise FileNotFoundError(f"Scaler not found at {scaler_path}")
        self.scaler = joblib.load(scaler_path)
        
        # Load schema
        try:
            self.schema = load_schema(schema_path)
        except FileNotFoundError:
            raise FileNotFoundError(f"Schema not found at {schema_path}")
    
    def predict_single(self, data_dict):
        """
        Predict on single transaction
        
        Args:
            data_dict: Dictionary with feature names as keys
        
        Returns:
            {
                'prediction': 'Fraud' or 'Legitimate',
                'probability': float,
                'confidence': float
            }
        """
        try:
            # Convert to DataFrame
            X = pd.DataFrame([data_dict])
            
            # Align features
            X = align_features(X, self.schema)
            
            # Scale
            X_scaled = pd.DataFrame(
                self.scaler.transform(X),
                columns=X.columns
            )
            
            # Predict
            prediction = self.model.predict(X_scaled)[0]
            
            # Get probability
            if hasattr(self.model, 'predict_proba'):
                proba = self.model.predict_proba(X_scaled)[0]
                probability = float(proba[1])  # Probability of fraud
                confidence = float(max(proba))
            else:
                probability = float(prediction)
                confidence = 1.0 if prediction == 1 else 0.5
            
            prediction_text = "❌ Fraud" if prediction == 1 else "✅ Legitimate"
            
            return {
                'prediction': prediction_text,
                'raw_prediction': int(prediction),
                'probability': round(probability, 4),
                'confidence': round(confidence, 4)
            }
        
        except Exception as e:
            raise Exception(f"Prediction error: {str(e)}")
    
    def predict_batch(self, df):
        """
        Predict on batch (DataFrame or CSV data)
        
        Args:
            df: DataFrame with transaction data
        
        Returns:
            DataFrame with predictions
        """
        try:
            # Align features
            X = align_features(df.copy(), self.schema)
            
            # Scale
            X_scaled = pd.DataFrame(
                self.scaler.transform(X),
                columns=X.columns
            )
            
            # Predict
            predictions = self.model.predict(X_scaled)
            
            # Get probabilities
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(X_scaled)[:, 1]
            else:
                probabilities = predictions.astype(float)
            
            # Create result DataFrame
            result = df.copy()
            result['Prediction'] = ['❌ Fraud' if p == 1 else '✅ Legitimate' for p in predictions]
            result['Probability'] = [round(p, 4) for p in probabilities]
            result['Raw_Prediction'] = predictions
            
            return result
        
        except Exception as e:
            raise Exception(f"Batch prediction error: {str(e)}")
    
    def get_required_features(self):
        """Get list of required features"""
        return self.schema
