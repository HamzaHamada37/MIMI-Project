#!/usr/bin/env python3
"""
Script to train ML pipeline for revenue prediction
"""

import pandas as pd
import numpy as np
import os
import sys
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ML imports
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
import joblib

def create_features(df):
    """Create additional features for the model"""
    df = df.copy()
    
    # Revenue per client
    df['revenue_per_client'] = df['total_revenue'] / df['client_count']
    
    # Budget efficiency (revenue per budget unit)
    df['budget_efficiency'] = df['total_revenue'] / (df['baseline_budget'] + 1)
    
    # Client density categories
    df['client_size_category'] = pd.cut(
        df['client_count'], 
        bins=[0, 5, 20, 50, float('inf')], 
        labels=['small', 'medium', 'large', 'enterprise']
    )
    
    # Revenue categories
    df['revenue_category'] = pd.cut(
        df['total_revenue'], 
        bins=[0, 1000, 10000, 50000, float('inf')], 
        labels=['low', 'medium', 'high', 'premium']
    )
    
    return df

def train_revenue_model():
    """Train ML pipeline for revenue prediction"""
    
    # Load aggregated data
    data_path = os.path.join('data', 'groups_agg_baseline.csv')
    
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found. Run aggregate_groups.py first.")
        return False
    
    try:
        print("Loading aggregated data...")
        df = pd.read_csv(data_path)
        
        print(f"Loaded {len(df)} groups")
        
        # Create additional features
        print("Creating features...")
        df = create_features(df)
        
        # Define features and target
        categorical_features = ['city', 'agency', 'sector', 'client_size_category', 'revenue_category']
        numerical_features = ['client_count', 'baseline_budget', 'avg_revenue', 'std_revenue', 
                            'total_amount_1', 'total_amount_2', 'revenue_per_client', 'budget_efficiency']
        
        # Filter features that exist in the dataframe
        categorical_features = [f for f in categorical_features if f in df.columns]
        numerical_features = [f for f in numerical_features if f in df.columns]
        
        all_features = categorical_features + numerical_features
        target = 'total_revenue'
        
        print(f"Using {len(all_features)} features: {all_features}")
        
        # Prepare data
        X = df[all_features].copy()
        y = df[target].copy()

        # Handle missing values and convert categorical columns to string
        for col in categorical_features:
            # Convert to string to avoid categorical issues
            X[col] = X[col].astype(str)
            X[col] = X[col].replace('nan', 'unknown')
            X[col] = X[col].fillna('unknown')

        for col in numerical_features:
            X[col] = X[col].fillna(X[col].median())

        # Split data
        print("Splitting data...")
        # Use simple random split instead of stratified to avoid issues
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        print(f"Training set: {len(X_train)} samples")
        print(f"Test set: {len(X_test)} samples")
        
        # Create preprocessing pipeline
        print("Creating preprocessing pipeline...")
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), numerical_features),
                ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
            ]
        )
        
        # Create full pipeline
        pipeline = Pipeline([
            ('preprocessor', preprocessor),
            ('regressor', RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            ))
        ])
        
        # Train model
        print("Training model...")
        pipeline.fit(X_train, y_train)
        
        # Make predictions
        print("Making predictions...")
        y_train_pred = pipeline.predict(X_train)
        y_test_pred = pipeline.predict(X_test)
        
        # Calculate metrics
        train_mse = mean_squared_error(y_train, y_train_pred)
        test_mse = mean_squared_error(y_test, y_test_pred)
        train_r2 = r2_score(y_train, y_train_pred)
        test_r2 = r2_score(y_test, y_test_pred)
        train_mae = mean_absolute_error(y_train, y_train_pred)
        test_mae = mean_absolute_error(y_test, y_test_pred)
        
        print("\nModel Performance:")
        print(f"Training R²: {train_r2:.4f}")
        print(f"Test R²: {test_r2:.4f}")
        print(f"Training RMSE: {np.sqrt(train_mse):.2f}")
        print(f"Test RMSE: {np.sqrt(test_mse):.2f}")
        print(f"Training MAE: {train_mae:.2f}")
        print(f"Test MAE: {test_mae:.2f}")
        
        # Feature importance
        print("\nExtracting feature importance...")
        feature_names = (numerical_features + 
                        list(pipeline.named_steps['preprocessor']
                            .named_transformers_['cat']
                            .get_feature_names_out(categorical_features)))
        
        importances = pipeline.named_steps['regressor'].feature_importances_
        
        feature_importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        print("Top 10 most important features:")
        print(feature_importance_df.head(10))
        
        # Save artifacts
        print("\nSaving model artifacts...")
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
        
        # Save preprocessor and model separately for flexibility
        joblib.dump(pipeline.named_steps['preprocessor'], 'models/preprocessor.joblib')
        joblib.dump(pipeline.named_steps['regressor'], 'models/revenue_model.joblib')
        
        # Save full pipeline
        joblib.dump(pipeline, 'models/full_pipeline.joblib')
        
        # Save feature importance
        feature_importance_df.to_csv('models/feature_importances.csv', index=False)
        
        # Save model metadata
        metadata = {
            'model_type': 'RandomForestRegressor',
            'training_date': datetime.now().isoformat(),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'features': all_features,
            'categorical_features': categorical_features,
            'numerical_features': numerical_features,
            'target': target,
            'metrics': {
                'train_r2': float(train_r2),
                'test_r2': float(test_r2),
                'train_rmse': float(np.sqrt(train_mse)),
                'test_rmse': float(np.sqrt(test_mse)),
                'train_mae': float(train_mae),
                'test_mae': float(test_mae)
            },
            'hyperparameters': {
                'n_estimators': 100,
                'max_depth': 10,
                'min_samples_split': 5,
                'min_samples_leaf': 2,
                'random_state': 42
            }
        }
        
        with open('models/model_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print("Model artifacts saved:")
        print("- models/preprocessor.joblib")
        print("- models/revenue_model.joblib")
        print("- models/full_pipeline.joblib")
        print("- models/feature_importances.csv")
        print("- models/model_metadata.json")
        
        return True
        
    except Exception as e:
        print(f"Error training model: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = train_revenue_model()
    if success:
        print("\nModel training completed successfully!")
    else:
        print("\nModel training failed!")
        sys.exit(1)
