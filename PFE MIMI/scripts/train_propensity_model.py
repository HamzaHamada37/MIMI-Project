#!/usr/bin/env python3
"""
Campaign Propensity Model Training Script for MIMI

This script trains a logistic regression classifier to predict client response
propensity to marketing campaigns using synthetic campaign exposure data.

Author: MIMI Development Team
Date: 2024
"""

import pandas as pd
import numpy as np
import joblib
import os
import sys
from datetime import datetime
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, 
    precision_recall_curve, roc_curve, average_precision_score
)
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
# Optional visualization imports (not required for core functionality)
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

def load_and_prepare_data(data_path="data/synthetic_campaigns.csv"):
    """
    Load and prepare the synthetic campaign data for training
    
    Args:
        data_path (str): Path to the campaign data CSV
        
    Returns:
        tuple: (X, y, feature_names, encoders)
    """
    print(f"📊 Loading campaign data from {data_path}...")
    
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found: {data_path}")
    
    df = pd.read_csv(data_path)
    print(f"   Loaded {len(df):,} campaign records")
    print(f"   Response rate: {df['response'].mean():.2%}")
    
    # Feature engineering
    print("🔧 Engineering features...")
    
    # Log transformations for skewed numerical features
    df['log_balance'] = np.log1p(df['balance_TND'])
    df['log_campaign_budget'] = np.log1p(df['campaign_budget_TND'])
    
    # Interaction features
    df['balance_tenure_interaction'] = df['log_balance'] * df['tenure_years']
    df['budget_potential_interaction'] = df['log_campaign_budget'] * df['market_potential_score']
    
    # Temporal features
    df['exposure_date'] = pd.to_datetime(df['exposure_date'])
    df['exposure_month'] = df['exposure_date'].dt.month
    df['exposure_quarter'] = df['exposure_date'].dt.quarter
    df['days_since_exposure'] = (datetime.now() - df['exposure_date']).dt.days
    
    # Define features for the model
    numerical_features = [
        'log_balance', 'tx_count_12m', 'tenure_years', 'log_campaign_budget',
        'market_potential_score', 'balance_tenure_interaction', 
        'budget_potential_interaction', 'exposure_month'
    ]
    
    categorical_features = [
        'city', 'sector', 'campaign_channel', 'age_group', 'client_segment'
    ]
    
    # Prepare feature matrix
    X = df[numerical_features + categorical_features].copy()
    y = df['response'].values
    
    print(f"   Features: {len(numerical_features)} numerical, {len(categorical_features)} categorical")
    print(f"   Target distribution: {np.bincount(y)} (0: No Response, 1: Response)")
    
    return X, y, numerical_features, categorical_features, df

def create_preprocessing_pipeline(numerical_features, categorical_features):
    """
    Create preprocessing pipeline for features
    
    Args:
        numerical_features (list): List of numerical feature names
        categorical_features (list): List of categorical feature names
        
    Returns:
        ColumnTransformer: Preprocessing pipeline
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numerical_features),
            ('cat', OneHotEncoder(drop='first', sparse_output=False), categorical_features)
        ]
    )
    
    return preprocessor

def train_models(X, y, numerical_features, categorical_features):
    """
    Train multiple models and select the best one
    
    Args:
        X (pd.DataFrame): Feature matrix
        y (np.array): Target vector
        numerical_features (list): Numerical feature names
        categorical_features (list): Categorical feature names
        
    Returns:
        tuple: (best_model, preprocessor, model_metrics)
    """
    print("🤖 Training propensity models...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"   Training set: {len(X_train):,} samples")
    print(f"   Test set: {len(X_test):,} samples")
    
    # Create preprocessing pipeline
    preprocessor = create_preprocessing_pipeline(numerical_features, categorical_features)
    
    # Fit preprocessor
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)
    
    # Define models to try
    models = {
        'logistic_regression': LogisticRegression(
            random_state=42, 
            max_iter=1000,
            class_weight='balanced'  # Handle class imbalance
        ),
        'random_forest': RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight='balanced',
            max_depth=10
        )
    }
    
    model_results = {}
    
    for name, model in models.items():
        print(f"\n   Training {name}...")
        
        # Train model
        model.fit(X_train_processed, y_train)
        
        # Predictions
        y_pred = model.predict(X_test_processed)
        y_pred_proba = model.predict_proba(X_test_processed)[:, 1]
        
        # Metrics
        auc_score = roc_auc_score(y_test, y_pred_proba)
        avg_precision = average_precision_score(y_test, y_pred_proba)
        
        # Cross-validation
        cv_scores = cross_val_score(
            model, X_train_processed, y_train, 
            cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
            scoring='roc_auc'
        )
        
        model_results[name] = {
            'model': model,
            'auc_score': auc_score,
            'avg_precision': avg_precision,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba
        }
        
        print(f"     AUC: {auc_score:.4f}")
        print(f"     Avg Precision: {avg_precision:.4f}")
        print(f"     CV AUC: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
    
    # Select best model based on AUC
    best_model_name = max(model_results.keys(), key=lambda k: model_results[k]['auc_score'])
    best_model = model_results[best_model_name]['model']
    
    print(f"\n🏆 Best model: {best_model_name}")
    print(f"   AUC Score: {model_results[best_model_name]['auc_score']:.4f}")
    
    # Detailed evaluation of best model
    y_pred_best = model_results[best_model_name]['y_pred']
    y_pred_proba_best = model_results[best_model_name]['y_pred_proba']
    
    print(f"\n📈 Detailed Performance Metrics:")
    print(classification_report(y_test, y_pred_best))
    
    # Feature importance (if available)
    if hasattr(best_model, 'feature_importances_'):
        feature_names = (numerical_features + 
                        list(preprocessor.named_transformers_['cat'].get_feature_names_out(categorical_features)))
        
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(f"\n🔍 Top 10 Feature Importances:")
        for _, row in importance_df.head(10).iterrows():
            print(f"   {row['feature']}: {row['importance']:.4f}")
    
    elif hasattr(best_model, 'coef_'):
        feature_names = (numerical_features + 
                        list(preprocessor.named_transformers_['cat'].get_feature_names_out(categorical_features)))
        
        coef_df = pd.DataFrame({
            'feature': feature_names,
            'coefficient': best_model.coef_[0]
        }).sort_values('coefficient', key=abs, ascending=False)
        
        print(f"\n🔍 Top 10 Feature Coefficients:")
        for _, row in coef_df.head(10).iterrows():
            print(f"   {row['feature']}: {row['coefficient']:.4f}")
    
    return best_model, preprocessor, model_results[best_model_name], X_test, y_test

def save_model_artifacts(model, preprocessor, model_metrics, output_dir="models"):
    """
    Save trained model and preprocessing pipeline
    
    Args:
        model: Trained model
        preprocessor: Preprocessing pipeline
        model_metrics (dict): Model performance metrics
        output_dir (str): Directory to save model artifacts
    """
    print(f"💾 Saving model artifacts to {output_dir}/...")
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Save model
    model_path = os.path.join(output_dir, "propensity_model.joblib")
    joblib.dump(model, model_path)
    
    # Save preprocessor
    preprocessor_path = os.path.join(output_dir, "propensity_preprocessor.joblib")
    joblib.dump(preprocessor, preprocessor_path)
    
    # Save model metadata
    metadata = {
        'model_type': type(model).__name__,
        'training_date': datetime.now().isoformat(),
        'auc_score': model_metrics['auc_score'],
        'avg_precision': model_metrics['avg_precision'],
        'cv_mean': model_metrics['cv_mean'],
        'cv_std': model_metrics['cv_std'],
        'model_path': model_path,
        'preprocessor_path': preprocessor_path
    }
    
    metadata_path = os.path.join(output_dir, "propensity_model_metadata.json")
    import json
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"   ✅ Model saved: {model_path}")
    print(f"   ✅ Preprocessor saved: {preprocessor_path}")
    print(f"   ✅ Metadata saved: {metadata_path}")
    
    return model_path, preprocessor_path, metadata_path

def main():
    """Main training pipeline"""
    print("🚀 Starting Campaign Propensity Model Training")
    print("=" * 50)
    
    try:
        # Load and prepare data
        X, y, numerical_features, categorical_features, df = load_and_prepare_data()
        
        # Train models
        best_model, preprocessor, model_metrics, X_test, y_test = train_models(
            X, y, numerical_features, categorical_features
        )
        
        # Save model artifacts
        model_path, preprocessor_path, metadata_path = save_model_artifacts(
            best_model, preprocessor, model_metrics
        )
        
        print("\n🎉 Model training completed successfully!")
        print(f"   Final AUC Score: {model_metrics['auc_score']:.4f}")
        print(f"   Model ready for deployment in MIMI Campaign Simulator")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during model training: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
