"""
Model Evaluator - Evaluate models and generate metrics & visualizations
"""
import pandas as pd
import numpy as np
from sklearn.metrics import (
    precision_score, recall_score, f1_score, confusion_matrix,
    roc_curve, auc, precision_recall_curve, accuracy_score
)
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64


class ModelEvaluator:
    """Evaluate model performance"""
    
    def __init__(self):
        self.metrics = {}
        self.best_model = None
        self.best_score = 0
    
    def evaluate_models(self, predictions, probabilities, y_test):
        """
        Evaluate all models
        
        Args:
            predictions: Dict of predictions {model_name: predictions}
            probabilities: Dict of probabilities {model_name: probabilities}
            y_test: True labels
        
        Returns:
            Dictionary of metrics for each model
        """
        self.metrics = {}
        
        for model_name in predictions.keys():
            y_pred = predictions[model_name]
            y_proba = probabilities[model_name]
            
            metrics = {
                'accuracy': float(accuracy_score(y_test, y_pred)),
                'precision': float(precision_score(y_test, y_pred, zero_division=0)),
                'recall': float(recall_score(y_test, y_pred, zero_division=0)),
                'f1': float(f1_score(y_test, y_pred, zero_division=0)),
                'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
            }
            
            # Calculate ROC-AUC if probabilities available
            try:
                fpr, tpr, _ = roc_curve(y_test, y_proba)
                metrics['auc'] = float(auc(fpr, tpr))
            except Exception:
                metrics['auc'] = 0.0
            
            self.metrics[model_name] = metrics
        
        return self.metrics
    
    def select_best_model(self):
        """
        Select best model based on:
        1. Highest Recall (catch fraud)
        2. Strong F1-score
        
        Returns:
            Best model name
        """
        if not self.metrics:
            return None
        
        # Score based on recall (most important) and f1-score
        scores = {}
        for model_name, metrics in self.metrics.items():
            # Weight: 60% recall + 40% f1-score
            score = (metrics['recall'] * 0.6) + (metrics['f1'] * 0.4)
            scores[model_name] = score
        
        self.best_model = max(scores, key=scores.get)
        self.best_score = scores[self.best_model]
        
        return self.best_model
    
    def get_metrics_dataframe(self):
        """Get metrics as DataFrame"""
        data = []
        for model_name, metrics in self.metrics.items():
            data.append({
                'Model': model_name,
                'Accuracy': f"{metrics['accuracy']:.4f}",
                'Precision': f"{metrics['precision']:.4f}",
                'Recall': f"{metrics['recall']:.4f}",
                'F1-Score': f"{metrics['f1']:.4f}",
                'AUC': f"{metrics['auc']:.4f}"
            })
        
        return pd.DataFrame(data)
    
    def plot_confusion_matrix(self, predictions, y_test, model_name=None):
        """
        Plot confusion matrix
        
        Returns:
            Matplotlib figure
        """
        if model_name is None:
            model_name = self.best_model
        
        y_pred = predictions[model_name]
        cm = confusion_matrix(y_test, y_pred)
        
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax, cbar=False)
        ax.set_xlabel('Predicted')
        ax.set_ylabel('Actual')
        ax.set_title(f'Confusion Matrix - {model_name}')
        ax.set_xticklabels(['Legitimate', 'Fraud'])
        ax.set_yticklabels(['Legitimate', 'Fraud'])
        
        return fig
    
    def plot_roc_curve(self, probabilities, y_test, model_name=None):
        """
        Plot ROC curve
        
        Returns:
            Matplotlib figure
        """
        if model_name is None:
            model_name = self.best_model
        
        y_proba = probabilities[model_name]
        fpr, tpr, _ = roc_curve(y_test, y_proba)
        roc_auc = auc(fpr, tpr)
        
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.4f})')
        ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier')
        ax.set_xlim([0.0, 1.0])
        ax.set_ylim([0.0, 1.05])
        ax.set_xlabel('False Positive Rate')
        ax.set_ylabel('True Positive Rate')
        ax.set_title(f'ROC Curve - {model_name}')
        ax.legend(loc="lower right")
        ax.grid(alpha=0.3)
        
        return fig
    
    def plot_precision_recall_curve(self, probabilities, y_test, model_name=None):
        """
        Plot Precision-Recall curve
        
        Returns:
            Matplotlib figure
        """
        if model_name is None:
            model_name = self.best_model
        
        y_proba = probabilities[model_name]
        precision, recall, _ = precision_recall_curve(y_test, y_proba)
        pr_auc = auc(recall, precision)
        
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(recall, precision, color='blue', lw=2, label=f'PR curve (AUC = {pr_auc:.4f})')
        ax.set_xlabel('Recall')
        ax.set_ylabel('Precision')
        ax.set_title(f'Precision-Recall Curve - {model_name}')
        ax.legend(loc="best")
        ax.grid(alpha=0.3)
        ax.set_xlim([0.0, 1.0])
        ax.set_ylim([0.0, 1.05])
        
        return fig
    
    def plot_class_distribution(self, y):
        """Plot class distribution"""
        fig, ax = plt.subplots(figsize=(8, 5))
        
        class_counts = pd.Series(y).value_counts()
        colors = ['#2ecc71', '#e74c3c']  # Green for legitimate, Red for fraud
        
        bars = ax.bar(range(len(class_counts)), class_counts.values, color=colors[:len(class_counts)])
        ax.set_xticks(range(len(class_counts)))
        ax.set_xticklabels(['Legitimate' if i == 0 else 'Fraud' for i in range(len(class_counts))])
        ax.set_ylabel('Count')
        ax.set_title('Class Distribution')
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom')
        
        return fig
    
    def fig_to_base64(self, fig):
        """Convert matplotlib figure to base64"""
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode()
        plt.close(fig)
        return image_base64
