"""
Sample Data Generator for Fraud Detection System
Generates synthetic fraud detection dataset for testing
"""
import pandas as pd
import numpy as np
from pathlib import Path

def generate_sample_dataset(n_samples=5000, fraud_rate=0.05, output_path='data/raw/sample_fraud.csv'):
    """
    Generate synthetic fraud detection dataset
    
    Args:
        n_samples: Number of transactions
        fraud_rate: Percentage of fraudulent transactions (0.0-1.0)
        output_path: Path to save CSV
    """
    np.random.seed(42)
    
    print(f"📊 Generating {n_samples} transactions ({fraud_rate*100:.1f}% fraud rate)...")
    
    # Generate features
    n_fraud = int(n_samples * fraud_rate)
    n_legit = n_samples - n_fraud
    
    # For fraudulent transactions (higher amounts, unusual patterns)
    fraud_data = {
        'amount': np.concatenate([
            np.random.exponential(500, n_fraud),  # Frauds: high amounts
            np.random.exponential(100, n_legit)   # Legitimate: lower amounts
        ]),
        'age': np.concatenate([
            np.random.normal(35, 10, n_fraud),    # Frauds: younger
            np.random.normal(45, 15, n_legit)     # Legitimate: older
        ]),
        'merchant_type': np.concatenate([
            np.random.choice(['online', 'atm', 'unknown'], n_fraud, p=[0.4, 0.4, 0.2]),
            np.random.choice(['online', 'retail', 'gas_station', 'atm'], n_legit, p=[0.2, 0.3, 0.3, 0.2])
        ]),
        'transaction_time': np.concatenate([
            np.random.randint(0, 24, n_fraud),    # Frauds: any time
            np.random.normal(12, 4, n_legit).astype(int) % 24  # Legitimate: daytime
        ]),
        'distance_from_home': np.concatenate([
            np.random.exponential(100, n_fraud),  # Frauds: far from home
            np.random.exponential(20, n_legit)    # Legitimate: near home
        ]),
        'days_since_last_transaction': np.concatenate([
            np.random.geometric(0.2, n_fraud),    # Frauds: irregular
            np.random.geometric(0.1, n_legit)     # Legitimate: regular
        ]),
        'num_transactions_today': np.concatenate([
            np.random.poisson(3, n_fraud),        # Frauds: many transactions
            np.random.poisson(1, n_legit)         # Legitimate: few transactions
        ]),
        'fraud': np.concatenate([
            np.ones(n_fraud, dtype=int),
            np.zeros(n_legit, dtype=int)
        ])
    }
    
    # Create DataFrame
    df = pd.DataFrame(fraud_data)
    
    # Shuffle rows
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Ensure positive values
    df['amount'] = df['amount'].abs()
    df['age'] = df['age'].abs().astype(int)
    df['distance_from_home'] = df['distance_from_home'].abs()
    df['days_since_last_transaction'] = df['days_since_last_transaction'].abs().astype(int)
    df['num_transactions_today'] = df['num_transactions_today'].astype(int)
    
    # Create output directory
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Save
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ Dataset saved to: {output_path}")
    print(f"\n📊 Dataset Statistics:")
    print(f"  - Total transactions: {len(df)}")
    print(f"  - Fraudulent: {df['fraud'].sum()} ({df['fraud'].sum()/len(df)*100:.2f}%)")
    print(f"  - Legitimate: {(1-df['fraud']).sum()} ({(1-df['fraud']).sum()/len(df)*100:.2f}%)")
    print(f"\n📈 Feature Preview:")
    print(df.head(10))
    
    return df

if __name__ == "__main__":
    # Generate default dataset
    generate_sample_dataset()
    
    # Optional: Generate additional variants
    print("\n" + "="*60)
    print("💡 To generate different datasets, use:")
    print("="*60)
    print("from generate_sample_data import generate_sample_dataset")
    print()
    print("# Large dataset with high imbalance")
    print("generate_sample_dataset(n_samples=50000, fraud_rate=0.01)")
    print()
    print("# Balanced dataset")
    print("generate_sample_dataset(n_samples=1000, fraud_rate=0.5)")
