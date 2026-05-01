"""
Data Handler - Load, validate, and explore datasets
"""
import pandas as pd
import numpy as np
from pathlib import Path
from .utils import clean_column_names, identify_target_column, validate_data


class DataHandler:
    """Handles dataset loading and exploration"""
    
    def __init__(self):
        self.df = None
        self.numeric_cols = []
        self.categorical_cols = []
        self.target_col = None
    
    def load_dataset(self, file_path):
        """
        Load dataset from CSV
        
        Args:
            file_path: Path to CSV file
        
        Returns:
            Loaded DataFrame
        """
        try:
            self.df = pd.read_csv(file_path)
            self.df = clean_column_names(self.df)
            
            # Validate
            is_valid, msg = validate_data(self.df)
            if not is_valid:
                raise ValueError(msg)
            
            self._detect_column_types()
            self._identify_target()
            
            return self.df
        
        except Exception as e:
            raise Exception(f"Error loading dataset: {str(e)}")
    
    def _detect_column_types(self):
        """Detect numeric and categorical columns"""
        if self.df is None:
            return
        
        self.numeric_cols = []
        self.categorical_cols = []
        
        for col in self.df.columns:
            if self.df[col].dtype in ['int64', 'float64', 'int32', 'float32']:
                self.numeric_cols.append(col)
            else:
                self.categorical_cols.append(col)
    
    def _identify_target(self):
        """Identify target column"""
        if self.df is None:
            return
        
        self.target_col = identify_target_column(self.df)
    
    def get_dataset_info(self):
        """Get detailed dataset information"""
        if self.df is None:
            return None
        
        return {
            'shape': self.df.shape,
            'numeric_columns': self.numeric_cols,
            'categorical_columns': self.categorical_cols,
            'target_column': self.target_col,
            'missing_values': self.df.isnull().sum().to_dict(),
            'data_types': self.df.dtypes.astype(str).to_dict(),
            'memory_usage': self.df.memory_usage(deep=True).sum() / 1024**2  # MB
        }
    
    def get_column_summary(self):
        """Get summary of all columns"""
        if self.df is None:
            return []
        
        summary = []
        for col in self.df.columns:
            col_info = {
                'name': col,
                'type': str(self.df[col].dtype),
                'non_null_count': self.df[col].notna().sum(),
                'null_count': self.df[col].isna().sum(),
                'unique_values': self.df[col].nunique()
            }
            
            if col in self.numeric_cols:
                col_info.update({
                    'min': float(self.df[col].min()),
                    'max': float(self.df[col].max()),
                    'mean': float(self.df[col].mean()),
                    'std': float(self.df[col].std())
                })
            
            summary.append(col_info)
        
        return summary
    
    def preview_data(self, rows=5):
        """Get preview of data"""
        if self.df is None:
            return None
        
        return self.df.head(rows)
    
    def set_target_column(self, col_name):
        """
        Manually set target column
        
        Args:
            col_name: Column name to use as target
        """
        if col_name not in self.df.columns:
            raise ValueError(f"Column '{col_name}' not found in dataset")
        
        self.target_col = col_name
    
    def get_target_distribution(self):
        """Get target class distribution"""
        if self.df is None or self.target_col is None:
            return None
        
        dist = self.df[self.target_col].value_counts()
        return dist.to_dict()
