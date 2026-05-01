# Fraud Detection System - Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Web App
```bash
streamlit run app/app.py
```

The app will open at `http://localhost:8501`

---

## 📊 Using Sample Dataset

### Option A: Use Your Own Dataset
1. Place CSV file in `data/raw/`
2. Open the app
3. Go to "📂 Upload Dataset"
4. Upload your CSV
5. System auto-detects columns
6. Select target column (fraud indicator)

### Option B: Generate Sample Data

Create a sample dataset using this Python script:

```python
import pandas as pd
import numpy as np

np.random.seed(42)

# Generate sample fraud detection data
n_samples = 5000
fraud_pct = 0.05

data = {
    'amount': np.random.exponential(100, n_samples),
    'age': np.random.normal(45, 15, n_samples),
    'merchant_type': np.random.choice(['online', 'retail', 'gas_station', 'atm'], n_samples),
    'duration': np.random.exponential(100, n_samples),
    'distance': np.random.exponential(50, n_samples),
    'fraud': np.random.choice([0, 1], n_samples, p=[1-fraud_pct, fraud_pct])
}

df = pd.DataFrame(data)
df.to_csv('data/raw/sample_fraud.csv', index=False)
print(f"✅ Sample dataset created: {len(df)} transactions")
```

---

## 🔄 Complete Workflow

```
1. Upload Dataset
   ↓
2. Train Model (auto selects best of 3 models)
   ↓
3. View Evaluation Dashboard
   ↓
4. Make Predictions
   - Single: Enter values manually
   - Batch: Upload CSV
   ↓
5. Download Results (CSV)
```

---

## 📈 What Happens During Training?

1. **Data Cleaning**
   - Removes ID columns
   - Handles missing values
   - Removes constant columns

2. **Preprocessing**
   - Encodes categorical variables
   - Scales features
   - Splits 80/20 (stratified)

3. **Imbalance Handling**
   - Detects class imbalance
   - Applies SMOTE if needed

4. **Model Training**
   - Trains 3 models:
     - Logistic Regression
     - Random Forest
     - XGBoost

5. **Evaluation**
   - Calculates metrics
   - Generates visualizations
   - Selects best model

---

## 🎯 Example Predictions

### Single Prediction
Input: `{'amount': 100, 'age': 25, 'merchant_type': 0, ...}`
Output: 
```
✅ Legitimate
Probability: 0.95
Confidence: 0.95
```

### Batch Prediction
Upload CSV → System processes → Download results

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Target column not found" | Click "Change target column" dropdown |
| "Missing columns" | System auto-adds with 0 values |
| "Wrong data types" | System auto-encodes categorical |
| "Imbalanced data" | SMOTE is applied automatically |

---

## 💡 Tips for Best Results

1. **Dataset Size**: Use ≥ 1000 samples
2. **Class Balance**: Ideal ratio is <1:5 imbalance (SMOTE handles it)
3. **Features**: Include relevant transaction features
4. **Target**: Must be binary (0/1 or Fraud/Legitimate)

---

## 📚 Next Steps

1. **Explore**: Check [notebooks/eda.ipynb](../notebooks/eda.ipynb) for data analysis
2. **Customize**: Modify model parameters in [src/model_trainer.py](../src/model_trainer.py)
3. **Deploy**: Use Docker or cloud platform
4. **Monitor**: Track model performance over time

---

## 🆘 Need Help?

- Read [README.md](../README.md) for detailed documentation
- Check examples in [notebooks/eda.ipynb](../notebooks/eda.ipynb)
- Review code comments in [src/](../src/)

**Happy fraud detecting! 🔍**
