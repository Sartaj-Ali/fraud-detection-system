"""
Utility functions for data handling and feature alignment
"""
import pandas as pd
import numpy as np
import json
from pathlib import Path


def clean_column_names(df):
    """Clean and standardize column names"""
    df.columns = df.columns.str.lower().str.strip().str.replace(' ', '_').str.replace('[^a-z0-9_]', '', regex=True)
    return df


def identify_target_column(df):
    """
    Automatically identify the target column
    Looks for common fraud/target column names
    """
    common_names = ['fraud', 'is_fraud', 'class', 'label', 'target', 'fraudulent', 'ifraud', 'fraud_class']
    
    for col in df.columns:
        if col.lower() in common_names:
            return col
    
    # If not found, return None and ask user
    return None


def validate_data(df):
    """
    Validate dataset structure
    Returns: (is_valid, error_message)
    """
    if df is None or len(df) == 0:
        return False, "Dataset is empty"
    
    if len(df.columns) == 0:
        return False, "Dataset has no columns"
    
    return True, "Dataset is valid"


def align_features(X, schema):
    """
    Align input features with trained schema
    - Remove extra columns
    - Add missing columns with default value
    - Reorder columns to match schema
    
    Args:
        X: Input features (DataFrame)
        schema: Feature schema (list of column names)
    
    Returns:
        Aligned DataFrame
    """
    # Remove extra columns
    X = X[[col for col in X.columns if col in schema]]
    
    # Add missing columns with 0
    for col in schema:
        if col not in X.columns:
            X[col] = 0
    
    # Reorder to match schema
    X = X[schema]
    
    return X


def save_schema(feature_names, path="models/schema.json"):
    """Save feature schema to JSON"""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        json.dump({'features': feature_names}, f, indent=4)


def load_schema(path="models/schema.json"):
    """Load feature schema from JSON"""
    if not Path(path).exists():
        raise FileNotFoundError(f"Schema file not found at {path}")
    
    with open(path, 'r') as f:
        data = json.load(f)
    
    return data['features']


def save_model_metadata(metadata, path="models/metadata.json"):
    """Save model metadata (column info, etc)"""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        json.dump(metadata, f, indent=4)


def load_model_metadata(path="models/metadata.json"):
    """Load model metadata"""
    if not Path(path).exists():
        return {}
    
    with open(path, 'r') as f:
        return json.load(f)
