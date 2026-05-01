"""
Feature Schema - Manage feature consistency across training and prediction
"""
import json
from pathlib import Path


class FeatureSchema:
    """Manage feature schema"""
    
    def __init__(self):
        self.features = []
        self.feature_info = {}
    
    def save(self, feature_names, path="models/schema.json"):
        """
        Save feature schema
        
        Args:
            feature_names: List of feature column names
            path: Path to save schema
        """
        self.features = feature_names
        
        schema = {
            'features': feature_names,
            'n_features': len(feature_names)
        }
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w') as f:
            json.dump(schema, f, indent=4)
    
    def load(self, path="models/schema.json"):
        """
        Load feature schema
        
        Args:
            path: Path to schema file
        
        Returns:
            List of feature names
        """
        if not Path(path).exists():
            raise FileNotFoundError(f"Schema file not found at {path}")
        
        with open(path, 'r') as f:
            schema = json.load(f)
        
        self.features = schema['features']
        return self.features
    
    def validate(self, input_features):
        """
        Validate input features against schema
        
        Args:
            input_features: List or DataFrame columns
        
        Returns:
            (is_valid, message)
        """
        if isinstance(input_features, (list, tuple)):
            input_cols = set(input_features)
        else:
            # DataFrame columns
            input_cols = set(input_features)
        
        schema_cols = set(self.features)
        
        if input_cols == schema_cols:
            return True, "Features match schema"
        
        missing = schema_cols - input_cols
        extra = input_cols - schema_cols
        
        msg = ""
        if missing:
            msg += f"Missing features: {missing}. "
        if extra:
            msg += f"Extra features: {extra}. "
        
        return False, msg
    
    def get_feature_count(self):
        """Get number of features"""
        return len(self.features)
    
    def get_features(self):
        """Get feature list"""
        return self.features.copy()
