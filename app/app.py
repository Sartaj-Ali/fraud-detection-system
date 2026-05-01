"""
Streamlit Web App - Fraud Detection System
"""
import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import (
    DataHandler, Preprocessor, ModelTrainer, ModelEvaluator,
    Predictor, FeatureSchema, utils
)

# Page config
st.set_page_config(
    page_title="Fraud Detection System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .fraud-badge {
        background-color: #e74c3c;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .legit-badge {
        background-color: #2ecc71;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_handler' not in st.session_state:
    st.session_state.data_handler = DataHandler()

if 'preprocessor' not in st.session_state:
    st.session_state.preprocessor = Preprocessor()

if 'model_trainer' not in st.session_state:
    st.session_state.model_trainer = ModelTrainer()

if 'evaluator' not in st.session_state:
    st.session_state.evaluator = ModelEvaluator()

if 'feature_schema' not in st.session_state:
    st.session_state.feature_schema = FeatureSchema()

if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False

if 'predictions_df' not in st.session_state:
    st.session_state.predictions_df = None


# Main app
def main():
    st.title("🔍 Fraud Detection System")
    st.markdown("### Advanced ML Platform for Detecting Fraudulent Transactions")
    st.markdown("---")
    
    # Sidebar navigation
    page = st.sidebar.radio(
        "Navigate",
        ["📂 Upload Dataset", "⚙️ Train Model", "📊 Evaluation Dashboard", "🔮 Predictions", "📥 Download Results"]
    )
    
    if page == "📂 Upload Dataset":
        page_upload_dataset()
    elif page == "⚙️ Train Model":
        page_train_model()
    elif page == "📊 Evaluation Dashboard":
        page_evaluation()
    elif page == "🔮 Predictions":
        page_predictions()
    elif page == "📥 Download Results":
        page_download()


def page_upload_dataset():
    st.header("📂 Upload Dataset")
    st.markdown("Upload a CSV file with transaction data")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv", key="dataset_upload")
    
    if uploaded_file is not None:
        try:
            # Load dataset
            df = st.session_state.data_handler.load_dataset(uploaded_file)
            
            st.success("✅ Dataset loaded successfully!")
            
            # Dataset info
            info = st.session_state.data_handler.get_dataset_info()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Rows", info['shape'][0])
            with col2:
                st.metric("Columns", info['shape'][1])
            with col3:
                st.metric("Memory (MB)", f"{info['memory_usage']:.2f}")
            with col4:
                st.metric("Missing Values", sum(info['missing_values'].values()))
            
            # Target column selection
            st.subheader("Target Column")
            
            if st.session_state.data_handler.target_col:
                st.info(f"Auto-detected target column: **{st.session_state.data_handler.target_col}**")
                
                if st.checkbox("Change target column"):
                    new_target = st.selectbox(
                        "Select target column",
                        df.columns,
                        key="target_select"
                    )
                    st.session_state.data_handler.set_target_column(new_target)
            else:
                st.warning("⚠️ Target column not auto-detected. Please select one:")
                target = st.selectbox(
                    "Select target column",
                    df.columns,
                    key="target_manual"
                )
                if target:
                    st.session_state.data_handler.set_target_column(target)
            
            # Show data preview
            st.subheader("Data Preview")
            st.dataframe(st.session_state.data_handler.preview_data(rows=10), use_container_width=True)
            
            # Show column summary
            st.subheader("Column Summary")
            summary = st.session_state.data_handler.get_column_summary()
            summary_df = pd.DataFrame(summary)
            st.dataframe(summary_df, use_container_width=True)
            
            # Show target distribution
            st.subheader("Target Class Distribution")
            if st.session_state.data_handler.target_col:
                target_dist = st.session_state.data_handler.get_target_distribution()
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Class 0 Count", target_dist.get(0, 0))
                with col2:
                    st.metric("Class 1 Count", target_dist.get(1, 0))
                
                # Visualize
                fig = st.session_state.evaluator.plot_class_distribution(df[st.session_state.data_handler.target_col])
                st.pyplot(fig, use_container_width=True)
        
        except Exception as e:
            st.error(f"❌ Error loading dataset: {str(e)}")


def page_train_model():
    st.header("⚙️ Train Model")
    
    if st.session_state.data_handler.df is None:
        st.warning("⚠️ Please upload a dataset first")
        return
    
    if st.session_state.data_handler.target_col is None:
        st.warning("⚠️ Please select a target column first")
        return
    
    st.markdown("### Training Configuration")
    
    col1, col2 = st.columns(2)
    with col1:
        test_size = st.slider("Test Set Size", 0.1, 0.5, 0.2, step=0.05)
    with col2:
        apply_smote = st.checkbox("Apply SMOTE (for imbalanced data)", value=True)
    
    if st.button("🚀 Start Training", key="train_button", use_container_width=True):
        try:
            with st.spinner("Preprocessing data..."):
                X_train, X_test, y_train, y_test = st.session_state.preprocessor.preprocess(
                    st.session_state.data_handler.df,
                    st.session_state.data_handler.target_col,
                    test_size=test_size,
                    apply_smote=apply_smote
                )
            
            st.success("✅ Preprocessing complete!")
            
            st.info(f"Training samples: {len(X_train)}, Test samples: {len(X_test)}")
            
            with st.spinner("Training models..."):
                # Train models
                st.session_state.model_trainer.train_models(X_train, y_train)
                
                # Make predictions
                predictions, probabilities = st.session_state.model_trainer.predict_all(X_test)
                
                # Evaluate
                st.session_state.evaluator.evaluate_models(predictions, probabilities, y_test)
            
            st.success("✅ Model training complete!")
            
            # Select best model
            best_model = st.session_state.evaluator.select_best_model()
            st.info(f"Best model selected: **{best_model}**")
            
            # Save artifacts
            with st.spinner("Saving model artifacts..."):
                st.session_state.feature_schema.save(X_train.columns.tolist())
                st.session_state.model_trainer.save_model(best_model)
                
                # Save scaler
                Path("models").mkdir(exist_ok=True)
                import joblib
                joblib.dump(st.session_state.preprocessor.scaler, "models/scaler.pkl")
            
            st.success("✅ Model artifacts saved!")
            st.session_state.model_trained = True
            
            # Store test data for evaluation
            st.session_state.predictions = predictions
            st.session_state.probabilities = probabilities
            st.session_state.y_test = y_test
            
            # Show metrics
            st.subheader("Model Performance")
            metrics_df = st.session_state.evaluator.get_metrics_dataframe()
            st.dataframe(metrics_df, use_container_width=True)
        
        except Exception as e:
            st.error(f"❌ Error during training: {str(e)}")


def page_evaluation():
    st.header("📊 Evaluation Dashboard")
    
    if not st.session_state.model_trained:
        st.warning("⚠️ Please train a model first")
        return
    
    # Get best model
    best_model = st.session_state.evaluator.best_model
    
    # Metrics table
    st.subheader("📈 Model Metrics")
    metrics_df = st.session_state.evaluator.get_metrics_dataframe()
    st.dataframe(metrics_df, use_container_width=True)
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Confusion Matrix")
        fig_cm = st.session_state.evaluator.plot_confusion_matrix(
            st.session_state.predictions,
            st.session_state.y_test
        )
        st.pyplot(fig_cm, use_container_width=True)
    
    with col2:
        st.subheader("Class Distribution (Test Set)")
        fig_dist = st.session_state.evaluator.plot_class_distribution(st.session_state.y_test)
        st.pyplot(fig_dist, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("ROC Curve")
        fig_roc = st.session_state.evaluator.plot_roc_curve(
            st.session_state.probabilities,
            st.session_state.y_test
        )
        st.pyplot(fig_roc, use_container_width=True)
    
    with col2:
        st.subheader("Precision-Recall Curve")
        fig_pr = st.session_state.evaluator.plot_precision_recall_curve(
            st.session_state.probabilities,
            st.session_state.y_test
        )
        st.pyplot(fig_pr, use_container_width=True)


def page_predictions():
    st.header("🔮 Predictions")
    
    if not st.session_state.model_trained:
        st.warning("⚠️ Please train a model first")
        return
    
    # Check if model files exist
    if not Path("models/model.pkl").exists():
        st.error("❌ Model files not found. Please train a model first.")
        return
    
    try:
        predictor = Predictor()
        
        tab1, tab2 = st.tabs(["Single Prediction", "Batch Prediction"])
        
        # Single Prediction Tab
        with tab1:
            st.subheader("🔮 Single Transaction Prediction")
            
            required_features = predictor.get_required_features()
            st.info(f"Required features: {', '.join(required_features)}")
            
            # Create input form
            input_data = {}
            
            col_count = 3
            cols = st.columns(col_count)
            
            for idx, feature in enumerate(required_features):
                with cols[idx % col_count]:
                    input_data[feature] = st.number_input(
                        f"**{feature}**",
                        value=0.0,
                        key=f"input_{feature}"
                    )
            
            if st.button("🎯 Predict", use_container_width=True):
                try:
                    result = predictor.predict_single(input_data)
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Prediction", result['prediction'])
                    with col2:
                        st.metric("Fraud Probability", f"{result['probability']:.2%}")
                    with col3:
                        st.metric("Confidence", f"{result['confidence']:.2%}")
                    
                    st.success("✅ Prediction complete!")
                
                except Exception as e:
                    st.error(f"❌ Prediction error: {str(e)}")
        
        # Batch Prediction Tab
        with tab2:
            st.subheader("📊 Batch Transaction Prediction")
            
            uploaded_csv = st.file_uploader("Upload CSV for batch prediction", type="csv", key="batch_upload")
            
            if uploaded_csv is not None:
                try:
                    df_batch = pd.read_csv(uploaded_csv)
                    
                    st.write(f"Loaded {len(df_batch)} transactions")
                    
                    if st.button("🚀 Predict Batch", use_container_width=True):
                        with st.spinner("Making predictions..."):
                            result_df = predictor.predict_batch(df_batch)
                        
                        st.session_state.predictions_df = result_df
                        
                        # Show results
                        st.subheader("Prediction Results")
                        
                        # Summary stats
                        fraud_count = (result_df['Raw_Prediction'] == 1).sum()
                        legit_count = (result_df['Raw_Prediction'] == 0).sum()
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total Transactions", len(result_df))
                        with col2:
                            st.metric("Fraudulent", fraud_count, delta=f"{fraud_count/len(result_df)*100:.1f}%")
                        with col3:
                            st.metric("Legitimate", legit_count, delta=f"{legit_count/len(result_df)*100:.1f}%")
                        
                        # Display results
                        display_cols = ['Prediction', 'Probability'] + [col for col in result_df.columns if col not in ['Prediction', 'Probability', 'Raw_Prediction']]
                        
                        st.dataframe(
                            result_df[display_cols[:10]],
                            use_container_width=True
                        )
                        
                        st.success("✅ Batch prediction complete!")
                
                except Exception as e:
                    st.error(f"❌ Batch prediction error: {str(e)}")
    
    except Exception as e:
        st.error(f"❌ Error loading model: {str(e)}")


def page_download():
    st.header("📥 Download Results")
    
    if st.session_state.predictions_df is None:
        st.warning("⚠️ No prediction results to download. Make batch predictions first.")
        return
    
    st.subheader("Download Prediction Results")
    
    # Prepare CSV
    csv = st.session_state.predictions_df.to_csv(index=False)
    
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name="fraud_detection_predictions.csv",
        mime="text/csv",
        use_container_width=True
    )
    
    st.info("✅ Click the button above to download the prediction results")


if __name__ == "__main__":
    main()
