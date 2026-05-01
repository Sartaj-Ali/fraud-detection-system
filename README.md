# 🔍 Fraud Detection System

### Advanced ML Platform for Detecting Fraudulent Transactions

A comprehensive web-based machine learning platform that detects fraudulent and legitimate transactions using multiple ML models, automatic data preprocessing, and SMOTE for handling class imbalance.

---

## 🎯 Features

✅ **Multi-Model Support**
- Logistic Regression
- Random Forest
- XGBoost

✅ **Intelligent Data Processing**
- Automatic column type detection
- Missing value handling
- Categorical encoding
- Feature scaling
- Class imbalance handling with SMOTE

✅ **Flexible Predictions**
- Single transaction prediction
- Batch CSV prediction
- Automatic feature alignment

✅ **Comprehensive Evaluation**
- Precision, Recall, F1-Score, Accuracy
- Confusion Matrix
- ROC Curve
- Precision-Recall Curve
- Automatic best model selection (based on Recall + F1-Score)

✅ **User-Friendly Web Interface**
- Dataset upload and preview
- Training dashboard
- Evaluation metrics & visualizations
- Prediction interface
- Results download

---

## 📋 Problem Statement

Fraud detection is critical for financial institutions, but traditional rule-based systems miss sophisticated fraudsters. This system uses machine learning to:

1. **Detect patterns** that humans might miss
2. **Handle imbalanced data** (fraud is rare)
3. **Work with different datasets** dynamically
4. **Provide explanations** with probability scores
5. **Batch process** large transaction volumes

---

## 🚀 Challenges & Solutions

### Challenge 1: Class Imbalance
**Problem**: Fraud cases are rare (typically <1% of transactions)
**Solution**: 
- SMOTE (Synthetic Minority Oversampling Technique)
- Stratified train-test split
- Focus on Recall metric (catch all fraud)

### Challenge 2: Feature Mismatch
**Problem**: Different datasets have different columns
**Solution**:
- Automatic feature schema management
- Feature alignment during prediction
- Missing columns auto-added with default values

### Challenge 3: Data Quality
**Problem**: Missing values, constant columns, wrong types
**Solution**:
- Automatic missing value handling
- Constant column removal
- ID column detection and removal
- Column type detection

---

## 📁 Project Structure

```
fraud-detection-system/
│
├── data/
│   └── raw/                    # Place your CSV datasets here
│
├── notebooks/
│   └── eda.ipynb              # Exploratory Data Analysis notebook
│
├── src/
│   ├── __init__.py
│   ├── data_handler.py        # Load and explore datasets
│   ├── preprocess.py          # Data cleaning and preprocessing
│   ├── feature_schema.py      # Feature schema management
│   ├── model_trainer.py       # Train multiple models
│   ├── evaluator.py           # Evaluate models and generate metrics
│   ├── predictor.py           # Load model and make predictions
│   └── utils.py               # Utility functions
│
├── models/
│   ├── model.pkl              # Trained model
│   ├── scaler.pkl             # Feature scaler
│   └── schema.json            # Feature schema
│
├── app/
│   └── app.py                 # Streamlit web application
│
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## 🧠 System Architecture

```
Upload Dataset
     ↓
Validate & Explore
     ↓
Clean Data
  ├─ Remove ID columns
  ├─ Remove constant columns
  ├─ Handle missing values
  └─ Remove high-missing columns
     ↓
Feature Engineering
  ├─ Detect column types
  ├─ Encode categorical
  └─ Separate X and y
     ↓
Handle Imbalance
  └─ Check ratio → Apply SMOTE if needed
     ↓
Train Models
  ├─ Logistic Regression
  ├─ Random Forest
  └─ XGBoost
     ↓
Evaluate Models
  ├─ Calculate metrics
  ├─ Generate visualizations
  └─ Select best (Recall + F1-Score)
     ↓
Save Artifacts
  ├─ model.pkl
  ├─ scaler.pkl
  └─ schema.json
     ↓
Prediction
  ├─ Single Transaction
  └─ Batch (CSV)
     ↓
Display Results + Metrics
```

---

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone or download the project**
```bash
cd fraud-detection-system
```

2. **Create virtual environment** (optional but recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run

### Option 1: Run Streamlit Web App
```bash
streamlit run app/app.py
```

The app will open at `http://localhost:8501`

### Workflow

1. **📂 Upload Dataset**
   - Upload CSV file with transaction data
   - System auto-detects column types
   - Select target column (fraud indicator)

2. **⚙️ Train Model**
   - Configure test size and SMOTE
   - Click "Start Training"
   - System trains all 3 models and selects the best

3. **📊 Evaluation Dashboard**
   - View performance metrics
   - See confusion matrix
   - Check ROC and Precision-Recall curves

4. **🔮 Predictions**
   - **Single**: Enter values for each feature
   - **Batch**: Upload CSV with multiple transactions

5. **📥 Download Results**
   - Download batch predictions as CSV

---

## 📊 Dataset Requirements

### CSV Format
- First row = column headers
- Rows = transactions
- One column must be target (fraud indicator)

### Example: Fraud Dataset
```csv
amount,age,merchant,duration,fraud
100,25,retail,30,0
5000,45,online,1800,1
50,30,gas_station,60,0
...
```

### Target Column Names (Auto-detected)
- `fraud`, `is_fraud`, `class`, `label`, `target`, `fraudulent`, `ifraud`, `fraud_class`

---

## 🎓 Model Selection Criteria

The system selects the best model based on:

1. **Recall Score (60% weight)** - Catch all fraudsters
2. **F1-Score (40% weight)** - Balance precision and recall

```
Score = (Recall × 0.6) + (F1-Score × 0.4)
Best Model = Maximum Score
```

Why Recall first? Because **missing fraud is more costly than false positives**.

---

## 📈 Key Metrics Explained

| Metric | Formula | Meaning |
|--------|---------|---------|
| **Accuracy** | (TP+TN)/(TP+TN+FP+FN) | Overall correctness |
| **Precision** | TP/(TP+FP) | Of predicted fraud, how many are actual |
| **Recall** | TP/(TP+FN) | Of actual fraud, how many did we catch |
| **F1-Score** | 2×(P×R)/(P+R) | Harmonic mean of precision & recall |
| **AUC** | Area under ROC | Overall model performance |

---

## ⚙️ Technical Details

### Preprocessing Pipeline

1. **Data Cleaning**
   - Remove ID columns (id, customer_id, transaction_id, etc.)
   - Remove constant columns
   - Remove columns with >50% missing values

2. **Missing Value Handling**
   - Numeric: Fill with median
   - Categorical: Fill with mode or 'Unknown'

3. **Feature Engineering**
   - Categorical encoding: LabelEncoder
   - Feature scaling: StandardScaler
   - Train-test split: 80/20 stratified

4. **Imbalance Handling**
   - Check class distribution
   - If imbalance ratio > 1.5: Apply SMOTE
   - SMOTE only applied to training data

### Model Training

Each model gets:
- Preprocessed training data
- Balanced (if needed)
- Trained with optimal parameters
- Evaluated on test set

### Feature Schema

Saved schema ensures predictions use correct features:
```json
{
    "features": ["amount", "age", "merchant_type", "duration"],
    "n_features": 4
}
```

---

## 🐛 Error Handling

System automatically handles:

| Error | Solution |
|-------|----------|
| Missing target column | User selects manually |
| Non-numeric data | Encoded with LabelEncoder |
| Missing columns in prediction | Added with 0 value |
| Extra columns in prediction | Removed before prediction |
| Imbalanced data | SMOTE applied |
| Wrong input shape | Clear error message |

---

## 📦 Dependencies

- **pandas**: Data manipulation
- **numpy**: Numerical computing
- **scikit-learn**: ML algorithms and preprocessing
- **xgboost**: Gradient boosting
- **imbalanced-learn**: SMOTE
- **matplotlib/seaborn**: Visualizations
- **joblib**: Model serialization
- **streamlit**: Web interface

---

## 🎯 Performance Tips

1. **Large Datasets** (>100k rows)
   - Consider downsampling
   - Use Random Forest instead of XGBoost

2. **Imbalanced Data**
   - Enable SMOTE
   - Monitor Recall metric
   - Adjust decision threshold

3. **Feature Engineering**
   - Remove highly correlated features
   - Scale features properly
   - Handle outliers

---

## 📝 Example Usage

### Python Script (Advanced)
```python
from src import DataHandler, Preprocessor, ModelTrainer, Evaluator, Predictor

# Load data
handler = DataHandler()
df = handler.load_dataset('data/raw/transactions.csv')

# Preprocess
preprocessor = Preprocessor()
X_train, X_test, y_train, y_test = preprocessor.preprocess(
    df,
    target_col='fraud'
)

# Train
trainer = ModelTrainer()
models = trainer.train_models(X_train, y_train)

# Evaluate
evaluator = ModelEvaluator()
predictions, probs = trainer.predict_all(X_test)
metrics = evaluator.evaluate_models(predictions, probs, y_test)
best_model = evaluator.select_best_model()

# Predict
predictor = Predictor()
result = predictor.predict_single({'amount': 100, 'age': 25})
print(result)  # {'prediction': '✅ Legitimate', 'probability': 0.95}
```

---

## 🔒 Production Deployment

For production use:

1. **Environment Variables**
   ```bash
   export MODEL_PATH="models/model.pkl"
   export SCALER_PATH="models/scaler.pkl"
   ```

2. **Docker** (Optional)
   ```bash
   docker build -t fraud-detection .
   docker run -p 8501:8501 fraud-detection
   ```

3. **API Endpoint** (Optional)
   - Wrap predictor in FastAPI
   - Deploy to cloud (AWS, GCP, Azure)

---

## 📚 Learning Resources

- [Scikit-learn Docs](https://scikit-learn.org/)
- [XGBoost Docs](https://xgboost.readthedocs.io/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [SMOTE Paper](https://arxiv.org/abs/1606.06909)

---

## 🤝 Contributing

Improvements welcome! Areas for enhancement:

- [ ] Deep learning models (LSTM, Autoencoders)
- [ ] Feature importance visualization
- [ ] Model retraining pipeline
- [ ] API endpoint
- [ ] Docker deployment
- [ ] Model monitoring and drift detection

---

## 📄 License

This project is open source and available for educational purposes.

---

## 🙋 FAQ

**Q: Can I use my own dataset?**
A: Yes! Upload any CSV with transaction data.

**Q: What if my target column has different name?**
A: System auto-detects common names or you select manually.

**Q: How do I improve accuracy?**
A: Get more data, engineer better features, tune model parameters.

**Q: Can I use this for production?**
A: Yes, but add monitoring, retraining, and A/B testing.

**Q: What about regulatory compliance (GDPR, etc)?**
A: Add explanation layer (SHAP) and audit logging for production.

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run app
streamlit run app/app.py

# 3. Open browser to localhost:8501

# 4. Upload dataset → Train → Predict!
```

---

**Built with ❤️ for fraud detection**
