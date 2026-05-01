"""
Data Preprocessing - Clean, transform, and prepare data for modeling
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
import warnings
warnings.filterwarnings('ignore')


class Preprocessor:
    """Handles data preprocessing"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        self.categorical_cols = []
        self.numeric_cols = []
    
    def preprocess(self, df, target_col, test_size=0.2, apply_smote=True):
        """
        Full preprocessing pipeline
        
        Args:
            df: DataFrame
            target_col: Target column name
            test_size: Test set size
            apply_smote: Whether to apply SMOTE for imbalance
        
        Returns:
            X_train, X_test, y_train, y_test
        """
        # Step 1: Clean data
        df = self._clean_data(df)
        
        # Step 2: Separate features and target
        X = df.drop(columns=[target_col])
        y = df[target_col]
        
        # Step 3: Handle categorical columns
        X = self._encode_categorical(X)
        
        # Step 4: Store feature names after encoding
        self.feature_names = X.columns.tolist()
        
        # Step 5: Train-test split (stratified)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Step 6: Scale features
        X_train = pd.DataFrame(
            self.scaler.fit_transform(X_train),
            columns=X_train.columns
        )
        
        X_test = pd.DataFrame(
            self.scaler.transform(X_test),
            columns=X_test.columns
        )
        
        # Step 7: Apply SMOTE if imbalanced
        if apply_smote:
            X_train, y_train = self._apply_smote(X_train, y_train)
        
        return X_train, X_test, y_train, y_test
    
    def _clean_data(self, df):
        """Clean data - remove ID columns, constant columns, handle missing values"""
        df = df.copy()
        
        # Remove ID columns (common patterns)
        id_patterns = ['id', 'index', 'transaction_id', 'customer_id', 'account_id']
        cols_to_drop = [col for col in df.columns if any(pat in col.lower() for pat in id_patterns)]
        df = df.drop(columns=cols_to_drop, errors='ignore')
        
        # Remove constant columns (only one unique value)
        const_cols = [col for col in df.columns if df[col].nunique() <= 1]
        df = df.drop(columns=const_cols, errors='ignore')
        
        # Remove columns with >50% missing values
        missing_threshold = len(df) * 0.5
        high_missing_cols = [col for col in df.columns if df[col].isnull().sum() > missing_threshold]
        df = df.drop(columns=high_missing_cols, errors='ignore')
        
        # Handle missing values
        # Numeric: fill with median
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().any():
                df[col].fillna(df[col].median(), inplace=True)
        
        # Categorical: fill with mode or 'Unknown'
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isnull().any():
                mode_val = df[col].mode()
                fill_val = mode_val[0] if len(mode_val) > 0 else 'Unknown'
                df[col].fillna(fill_val, inplace=True)
        
        return df
    
    def _encode_categorical(self, X):
        """Encode categorical columns using LabelEncoder"""
        X = X.copy()
        
        categorical_cols = X.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                X[col] = self.label_encoders[col].fit_transform(X[col].astype(str))
            else:
                X[col] = self.label_encoders[col].transform(X[col].astype(str))
        
        self.categorical_cols = categorical_cols.tolist()
        self.numeric_cols = [col for col in X.columns if col not in self.categorical_cols]
        
        return X
    
    def _apply_smote(self, X, y):
        """Apply SMOTE for handling imbalanced data"""
        try:
            # Check if imbalanced (ratio > 1:3)
            class_dist = y.value_counts()
            if len(class_dist) == 2:
                ratio = max(class_dist) / min(class_dist)
                if ratio > 1.5:  # Imbalanced
                    smote = SMOTE(random_state=42, k_neighbors=min(5, min(class_dist)-1))
                    X_resampled, y_resampled = smote.fit_resample(X, y)
                    return X_resampled, y_resampled
        except Exception as e:
            print(f"SMOTE warning: {str(e)}. Continuing without SMOTE.")
        
        return X, y
    
    def transform(self, X):
        """Transform new data using fitted preprocessor"""
        X = X.copy()
        
        # Encode categorical columns
        for col in self.categorical_cols:
            if col in self.label_encoders:
                try:
                    X[col] = self.label_encoders[col].transform(X[col].astype(str))
                except Exception:
                    # Handle unseen categories
                    X[col] = 0
        
        # Scale
        X = pd.DataFrame(
            self.scaler.transform(X),
            columns=X.columns
        )
        
        return X
