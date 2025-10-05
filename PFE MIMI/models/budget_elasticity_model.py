#!/usr/bin/env python3
"""
Comprehensive ML Pipeline for Budget Elasticity Analysis
========================================================

This module implements advanced machine learning models for marketing budget optimization:
1. Budget Response Model: Predict campaign response rates based on budget allocation
2. Revenue Elasticity Model: Calculate revenue sensitivity to budget changes  
3. ROI Optimization Model: Find optimal budget allocation across segments
4. Feature engineering for client segmentation and temporal patterns

Technical Implementation:
- Scikit-learn ensemble methods (Random Forest, Gradient Boosting)
- Time series components for seasonal effects
- Cross-validation and model evaluation
- Production-ready model serialization with joblib
"""

import pandas as pd
import numpy as np
import joblib
import json
import warnings
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from pathlib import Path

# Scikit-learn imports
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, TimeSeriesSplit
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import ElasticNet, Ridge
from sklearn.preprocessing import StandardScaler, LabelEncoder, PolynomialFeatures
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')

class BudgetElasticityAnalyzer:
    """
    Comprehensive ML pipeline for budget elasticity analysis and optimization
    """
    
    def __init__(self, data_path: str = 'marketing_budget_data.xlsx'):
        """
        Initialize the analyzer with marketing budget data
        
        Args:
            data_path: Path to the marketing budget dataset
        """
        self.data_path = data_path
        self.data = None
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.feature_importance = {}
        self.evaluation_metrics = {}
        
        # Model configurations
        self.model_configs = {
            'random_forest': {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 15, 20, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            },
            'gradient_boosting': {
                'n_estimators': [100, 200, 300],
                'learning_rate': [0.01, 0.1, 0.2],
                'max_depth': [3, 5, 7],
                'subsample': [0.8, 0.9, 1.0]
            },
            'elastic_net': {
                'alpha': [0.1, 1.0, 10.0],
                'l1_ratio': [0.1, 0.5, 0.7, 0.9]
            }
        }
        
        print("🚀 Budget Elasticity Analyzer initialized")
    
    def load_and_prepare_data(self) -> pd.DataFrame:
        """
        Load and prepare marketing budget data with comprehensive feature engineering
        
        Returns:
            Prepared dataset with engineered features
        """
        print("📊 Loading and preparing marketing budget data...")
        
        # Load the dataset
        self.data = pd.read_excel(self.data_path)
        print(f"   Loaded {len(self.data)} marketing campaigns")
        
        # Feature Engineering
        self.data = self._engineer_features(self.data)
        
        print(f"   Engineered {len(self.data.columns)} features")
        print(f"   Final dataset shape: {self.data.shape}")
        
        return self.data
    
    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Comprehensive feature engineering for budget elasticity analysis
        
        Args:
            df: Raw marketing campaign data
            
        Returns:
            DataFrame with engineered features
        """
        df = df.copy()
        
        # 1. Temporal Features
        df['month_num'] = pd.to_datetime(df['month']).dt.month
        df['quarter'] = pd.to_datetime(df['month']).dt.quarter
        df['is_peak_season'] = df['month_num'].isin([5, 6, 10, 11]).astype(int)
        df['is_low_season'] = df['month_num'].isin([1, 8]).astype(int)
        
        # 2. Budget Features
        df['budget_per_client'] = df['budget_allocated'] / df['client_count']
        df['log_budget'] = np.log1p(df['budget_allocated'])
        df['budget_squared'] = df['budget_allocated'] ** 2
        df['budget_sqrt'] = np.sqrt(df['budget_allocated'])
        
        # 3. Efficiency Metrics
        df['revenue_per_client'] = df['revenue_generated'] / df['client_count']
        df['budget_efficiency'] = df['revenue_generated'] / (df['budget_allocated'] + 1)
        df['response_efficiency'] = df['response_rate'] / (df['budget_per_client'] + 1)
        
        # 4. Segment Features
        # City size categories
        city_sizes = {
            'TUNIS': 'LARGE', 'SFAX': 'LARGE', 'SOUSSE': 'MEDIUM',
            'BEN AROUS': 'MEDIUM', 'ARIANA': 'MEDIUM', 'BIZERTE': 'SMALL',
            'KAIROUAN': 'SMALL', 'MONASTIR': 'SMALL', 'NABEUL': 'SMALL',
            'KASSERINE': 'SMALL', 'GRAND TUNIS': 'LARGE', 'CITE MAHRAJENE': 'MEDIUM'
        }
        df['city_size'] = df['city'].map(city_sizes).fillna('SMALL')
        
        # Campaign cost categories
        df['campaign_cost_category'] = pd.cut(
            df['budget_allocated'],
            bins=[0, 500, 1500, 5000, float('inf')],
            labels=['LOW', 'MEDIUM', 'HIGH', 'PREMIUM']
        )
        
        # 5. Interaction Features
        df['budget_x_season'] = df['budget_allocated'] * df['seasonal_factor']
        df['budget_x_clients'] = df['budget_allocated'] * df['client_count']
        df['response_x_budget'] = df['response_rate'] * df['budget_allocated']
        
        # 6. Aggregated Features (by segment)
        for group_col in ['city', 'sector', 'bank', 'campaign_type']:
            # Average metrics by segment
            group_stats = df.groupby(group_col).agg({
                'budget_allocated': ['mean', 'std'],
                'response_rate': ['mean', 'std'],
                'revenue_generated': ['mean', 'std']
            }).round(4)
            
            # Flatten column names
            group_stats.columns = [f'{group_col}_avg_{col[0]}' if col[1] == 'mean' 
                                 else f'{group_col}_std_{col[0]}' for col in group_stats.columns]
            
            # Merge back to main dataset
            df = df.merge(group_stats, left_on=group_col, right_index=True, how='left')
        
        # 7. Elasticity Features
        # Budget elasticity indicators
        df['budget_elasticity_indicator'] = (
            df['revenue_generated'] / df['budget_allocated']
        ).fillna(0)
        
        # Response elasticity
        df['response_elasticity_indicator'] = (
            df['response_rate'] * df['client_count'] / df['budget_allocated']
        ).fillna(0)
        
        return df
    
    def prepare_model_data(self, target_column: str) -> Tuple[pd.DataFrame, pd.Series, List[str]]:
        """
        Prepare data for model training with proper encoding and scaling
        
        Args:
            target_column: Name of the target variable
            
        Returns:
            Tuple of (features, target, feature_names)
        """
        # Define feature columns
        categorical_features = [
            'city', 'sector', 'bank', 'campaign_type', 'city_size', 'campaign_cost_category'
        ]
        
        numerical_features = [
            col for col in self.data.columns 
            if col not in categorical_features + [target_column, 'campaign_id', 'month']
            and self.data[col].dtype in ['int64', 'float64']
        ]
        
        # Prepare features
        X = self.data[categorical_features + numerical_features].copy()
        y = self.data[target_column].copy()
        
        # Handle categorical variables
        for col in categorical_features:
            if col not in self.encoders:
                self.encoders[col] = LabelEncoder()
                X[col] = self.encoders[col].fit_transform(X[col].astype(str))
            else:
                X[col] = self.encoders[col].transform(X[col].astype(str))
        
        # Handle missing values
        X = X.fillna(X.median())
        
        feature_names = list(X.columns)

        return X, y, feature_names

    def train_budget_response_model(self) -> Dict:
        """
        Train Budget Response Model: Predict campaign response rates based on budget allocation

        Returns:
            Dictionary with model performance metrics
        """
        print("🎯 Training Budget Response Model...")

        # Prepare data
        X, y, feature_names = self.prepare_model_data('response_rate')

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=pd.cut(y, bins=5, labels=False)
        )

        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['response_model'] = scaler

        # Train models
        models = {
            'random_forest': RandomForestRegressor(random_state=42),
            'gradient_boosting': GradientBoostingRegressor(random_state=42),
            'elastic_net': ElasticNet(random_state=42)
        }

        best_model = None
        best_score = -float('inf')
        results = {}

        for name, model in models.items():
            print(f"   Training {name}...")

            # Grid search for hyperparameter tuning
            if name in self.model_configs:
                grid_search = GridSearchCV(
                    model, self.model_configs[name],
                    cv=5, scoring='r2', n_jobs=-1, verbose=0
                )

                if name == 'elastic_net':
                    grid_search.fit(X_train_scaled, y_train)
                    y_pred = grid_search.predict(X_test_scaled)
                else:
                    grid_search.fit(X_train, y_train)
                    y_pred = grid_search.predict(X_test)

                model = grid_search.best_estimator_
            else:
                if name == 'elastic_net':
                    model.fit(X_train_scaled, y_train)
                    y_pred = model.predict(X_test_scaled)
                else:
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)

            # Evaluate model
            r2 = r2_score(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            mape = np.mean(np.abs((y_test - y_pred) / y_test)) * 100

            # Cross-validation
            if name == 'elastic_net':
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
            else:
                cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')

            results[name] = {
                'r2_score': r2,
                'mae': mae,
                'rmse': rmse,
                'mape': mape,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'best_params': getattr(model, 'best_params_', None) if hasattr(model, 'best_params_') else None
            }

            print(f"     R² Score: {r2:.4f}")
            print(f"     MAE: {mae:.4f}")
            print(f"     MAPE: {mape:.2f}%")
            print(f"     CV Score: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

            # Track best model
            if r2 > best_score:
                best_score = r2
                best_model = model

        # Save best model
        self.models['response_model'] = best_model

        # Feature importance for tree-based models
        if hasattr(best_model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': best_model.feature_importances_
            }).sort_values('importance', ascending=False)

            self.feature_importance['response_model'] = importance_df
            print(f"   Top 5 Important Features:")
            for idx, row in importance_df.head().iterrows():
                print(f"     {row['feature']}: {row['importance']:.4f}")

        self.evaluation_metrics['response_model'] = results
        print(f"✅ Budget Response Model trained successfully!")

        return results

    def train_revenue_elasticity_model(self) -> Dict:
        """
        Train Revenue Elasticity Model: Calculate revenue sensitivity to budget changes

        Returns:
            Dictionary with model performance metrics
        """
        print("💰 Training Revenue Elasticity Model...")

        # Prepare data with elasticity features
        X, y, feature_names = self.prepare_model_data('revenue_generated')

        # Add polynomial features for elasticity curves
        poly_features = ['budget_allocated', 'budget_per_client', 'response_rate']
        poly_indices = [i for i, name in enumerate(feature_names) if name in poly_features]

        if poly_indices:
            poly = PolynomialFeatures(degree=2, include_bias=False, interaction_only=True)
            X_poly_subset = poly.fit_transform(X.iloc[:, poly_indices])

            # Create polynomial feature names
            poly_feature_names = poly.get_feature_names_out([feature_names[i] for i in poly_indices])

            # Combine with original features
            X_combined = np.hstack([X.values, X_poly_subset])
            feature_names_combined = feature_names + list(poly_feature_names)

            X = pd.DataFrame(X_combined, columns=feature_names_combined)

        # Split data with time series consideration
        # Sort by month to maintain temporal order
        data_with_target = X.copy()
        data_with_target['target'] = y
        data_with_target['month'] = self.data['month']
        data_with_target = data_with_target.sort_values('month')

        # Use time series split
        tscv = TimeSeriesSplit(n_splits=5)

        # For final evaluation, use last 20% as test set
        split_idx = int(len(data_with_target) * 0.8)
        train_data = data_with_target.iloc[:split_idx]
        test_data = data_with_target.iloc[split_idx:]

        X_train = train_data.drop(['target', 'month'], axis=1)
        y_train = train_data['target']
        X_test = test_data.drop(['target', 'month'], axis=1)
        y_test = test_data['target']

        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['elasticity_model'] = scaler

        # Train models
        models = {
            'random_forest': RandomForestRegressor(random_state=42, n_estimators=200),
            'gradient_boosting': GradientBoostingRegressor(random_state=42, n_estimators=200),
            'ridge': Ridge(random_state=42)
        }

        best_model = None
        best_score = -float('inf')
        results = {}

        for name, model in models.items():
            print(f"   Training {name}...")

            # Time series cross-validation
            cv_scores = []
            for train_idx, val_idx in tscv.split(X_train):
                X_cv_train, X_cv_val = X_train.iloc[train_idx], X_train.iloc[val_idx]
                y_cv_train, y_cv_val = y_train.iloc[train_idx], y_train.iloc[val_idx]

                if name == 'ridge':
                    X_cv_train_scaled = scaler.fit_transform(X_cv_train)
                    X_cv_val_scaled = scaler.transform(X_cv_val)
                    model.fit(X_cv_train_scaled, y_cv_train)
                    y_cv_pred = model.predict(X_cv_val_scaled)
                else:
                    model.fit(X_cv_train, y_cv_train)
                    y_cv_pred = model.predict(X_cv_val)

                cv_scores.append(r2_score(y_cv_val, y_cv_pred))

            # Train final model
            if name == 'ridge':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)

            # Evaluate model
            r2 = r2_score(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            mape = np.mean(np.abs((y_test - y_pred) / (y_test + 1))) * 100  # Add 1 to avoid division by zero

            results[name] = {
                'r2_score': r2,
                'mae': mae,
                'rmse': rmse,
                'mape': mape,
                'cv_mean': np.mean(cv_scores),
                'cv_std': np.std(cv_scores)
            }

            print(f"     R² Score: {r2:.4f}")
            print(f"     MAE: {mae:.2f}")
            print(f"     MAPE: {mape:.2f}%")
            print(f"     CV Score: {np.mean(cv_scores):.4f} ± {np.std(cv_scores):.4f}")

            # Track best model
            if r2 > best_score:
                best_score = r2
                best_model = model

        # Save best model
        self.models['elasticity_model'] = best_model

        # Feature importance
        if hasattr(best_model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': list(X_train.columns),
                'importance': best_model.feature_importances_
            }).sort_values('importance', ascending=False)

            self.feature_importance['elasticity_model'] = importance_df
            print(f"   Top 5 Important Features:")
            for idx, row in importance_df.head().iterrows():
                print(f"     {row['feature']}: {row['importance']:.4f}")

        self.evaluation_metrics['elasticity_model'] = results
        print(f"✅ Revenue Elasticity Model trained successfully!")

        return results

    def train_roi_optimization_model(self) -> Dict:
        """
        Train ROI Optimization Model: Find optimal budget allocation across segments

        Returns:
            Dictionary with model performance metrics
        """
        print("📈 Training ROI Optimization Model...")

        # Prepare data for ROI prediction
        X, y, feature_names = self.prepare_model_data('roi')

        # Remove extreme outliers for better model performance
        q1, q3 = y.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        mask = (y >= lower_bound) & (y <= upper_bound)
        X_filtered = X[mask]
        y_filtered = y[mask]

        print(f"   Filtered {len(X) - len(X_filtered)} outliers")

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_filtered, y_filtered, test_size=0.2, random_state=42
        )

        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['roi_model'] = scaler

        # Train ensemble models
        models = {
            'random_forest': RandomForestRegressor(
                n_estimators=300, max_depth=15, min_samples_split=5,
                min_samples_leaf=2, random_state=42
            ),
            'gradient_boosting': GradientBoostingRegressor(
                n_estimators=200, learning_rate=0.1, max_depth=5,
                subsample=0.9, random_state=42
            ),
            'elastic_net': ElasticNet(alpha=1.0, l1_ratio=0.5, random_state=42)
        }

        best_model = None
        best_score = -float('inf')
        results = {}

        for name, model in models.items():
            print(f"   Training {name}...")

            # Train model
            if name == 'elastic_net':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                # Cross-validation
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                # Cross-validation
                cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')

            # Evaluate model
            r2 = r2_score(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))

            # Calculate MAPE with protection against division by zero
            mape = np.mean(np.abs((y_test - y_pred) / np.maximum(np.abs(y_test), 0.01))) * 100

            results[name] = {
                'r2_score': r2,
                'mae': mae,
                'rmse': rmse,
                'mape': mape,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std()
            }

            print(f"     R² Score: {r2:.4f}")
            print(f"     MAE: {mae:.4f}")
            print(f"     MAPE: {mape:.2f}%")
            print(f"     CV Score: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

            # Track best model
            if r2 > best_score:
                best_score = r2
                best_model = model

        # Save best model
        self.models['roi_model'] = best_model

        # Feature importance
        if hasattr(best_model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': best_model.feature_importances_
            }).sort_values('importance', ascending=False)

            self.feature_importance['roi_model'] = importance_df
            print(f"   Top 5 Important Features:")
            for idx, row in importance_df.head().iterrows():
                print(f"     {row['feature']}: {row['importance']:.4f}")

        self.evaluation_metrics['roi_model'] = results
        print(f"✅ ROI Optimization Model trained successfully!")

        return results

    def predict_optimal_budget_allocation(self, segment_data: pd.DataFrame,
                                        total_budget: float) -> pd.DataFrame:
        """
        Predict optimal budget allocation across segments using trained models

        Args:
            segment_data: DataFrame with segment characteristics
            total_budget: Total budget to allocate

        Returns:
            DataFrame with optimal budget allocations and predicted outcomes
        """
        if 'roi_model' not in self.models:
            raise ValueError("ROI model not trained. Call train_roi_optimization_model() first.")

        # Prepare segment data
        segment_features = self._prepare_segment_features(segment_data)

        # Scale features
        if 'roi_model' in self.scalers:
            segment_features_scaled = self.scalers['roi_model'].transform(segment_features)
            roi_predictions = self.models['roi_model'].predict(segment_features_scaled)
        else:
            roi_predictions = self.models['roi_model'].predict(segment_features)

        # Calculate optimal allocation based on predicted ROI
        segment_data = segment_data.copy()
        segment_data['predicted_roi'] = roi_predictions

        # Allocate budget proportionally to predicted ROI (with minimum allocation)
        positive_roi_mask = segment_data['predicted_roi'] > 0

        if positive_roi_mask.sum() > 0:
            # Allocate to positive ROI segments
            roi_weights = segment_data.loc[positive_roi_mask, 'predicted_roi']
            roi_weights = roi_weights / roi_weights.sum()

            segment_data.loc[positive_roi_mask, 'optimal_budget'] = (
                roi_weights * total_budget * 0.9  # Reserve 10% for minimum allocations
            )

            # Minimum allocation for other segments
            remaining_budget = total_budget * 0.1
            other_segments = len(segment_data) - positive_roi_mask.sum()
            if other_segments > 0:
                min_allocation = remaining_budget / other_segments
                segment_data.loc[~positive_roi_mask, 'optimal_budget'] = min_allocation
            else:
                # Redistribute remaining budget to positive ROI segments
                segment_data.loc[positive_roi_mask, 'optimal_budget'] += (
                    remaining_budget * roi_weights
                )
        else:
            # Equal allocation if no positive ROI predicted
            segment_data['optimal_budget'] = total_budget / len(segment_data)

        # Predict outcomes with optimal budget
        if 'response_model' in self.models and 'elasticity_model' in self.models:
            # Update budget features for prediction
            updated_features = self._update_budget_features(segment_data, 'optimal_budget')

            # Predict response rates
            if 'response_model' in self.scalers:
                response_features_scaled = self.scalers['response_model'].transform(updated_features)
                predicted_response = self.models['response_model'].predict(response_features_scaled)
            else:
                predicted_response = self.models['response_model'].predict(updated_features)

            # Predict revenue
            if 'elasticity_model' in self.scalers:
                revenue_features_scaled = self.scalers['elasticity_model'].transform(updated_features)
                predicted_revenue = self.models['elasticity_model'].predict(revenue_features_scaled)
            else:
                predicted_revenue = self.models['elasticity_model'].predict(updated_features)

            segment_data['predicted_response_rate'] = predicted_response
            segment_data['predicted_revenue'] = predicted_revenue
            segment_data['predicted_profit'] = (
                predicted_revenue - segment_data['optimal_budget']
            )

        return segment_data

    def _prepare_segment_features(self, segment_data: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare segment data features for model prediction

        Args:
            segment_data: Raw segment data

        Returns:
            Prepared features for model input
        """
        # This is a simplified version - in practice, you'd need to ensure
        # the features match exactly what the model was trained on
        features = segment_data.copy()

        # Apply same feature engineering as training
        features = self._engineer_features(features)

        # Select only the features used in training
        if hasattr(self, 'feature_names'):
            features = features[self.feature_names]

        return features

    def _update_budget_features(self, data: pd.DataFrame, budget_column: str) -> pd.DataFrame:
        """
        Update budget-related features with new budget allocation

        Args:
            data: DataFrame with segment data
            budget_column: Name of the budget column to use

        Returns:
            Updated features DataFrame
        """
        updated_data = data.copy()
        updated_data['budget_allocated'] = updated_data[budget_column]

        # Recalculate budget-dependent features
        updated_data['budget_per_client'] = (
            updated_data['budget_allocated'] / updated_data['client_count']
        )
        updated_data['log_budget'] = np.log1p(updated_data['budget_allocated'])
        updated_data['budget_squared'] = updated_data['budget_allocated'] ** 2
        updated_data['budget_sqrt'] = np.sqrt(updated_data['budget_allocated'])

        return updated_data

    def save_models(self, model_dir: str = 'models') -> Dict[str, str]:
        """
        Save trained models and artifacts using joblib

        Args:
            model_dir: Directory to save models

        Returns:
            Dictionary with saved file paths
        """
        model_dir = Path(model_dir)
        model_dir.mkdir(exist_ok=True)

        saved_files = {}

        # Save models
        for model_name, model in self.models.items():
            model_path = model_dir / f'{model_name}.joblib'
            joblib.dump(model, model_path)
            saved_files[f'{model_name}_model'] = str(model_path)
            print(f"✅ Saved {model_name} to {model_path}")

        # Save scalers
        for scaler_name, scaler in self.scalers.items():
            scaler_path = model_dir / f'{scaler_name}_scaler.joblib'
            joblib.dump(scaler, scaler_path)
            saved_files[f'{scaler_name}_scaler'] = str(scaler_path)

        # Save encoders
        for encoder_name, encoder in self.encoders.items():
            encoder_path = model_dir / f'{encoder_name}_encoder.joblib'
            joblib.dump(encoder, encoder_path)
            saved_files[f'{encoder_name}_encoder'] = str(encoder_path)

        # Save feature importance
        for model_name, importance_df in self.feature_importance.items():
            importance_path = model_dir / f'{model_name}_feature_importance.csv'
            importance_df.to_csv(importance_path, index=False)
            saved_files[f'{model_name}_importance'] = str(importance_path)

        # Save evaluation metrics
        metrics_path = model_dir / 'evaluation_metrics.json'
        with open(metrics_path, 'w') as f:
            json.dump(self.evaluation_metrics, f, indent=2)
        saved_files['evaluation_metrics'] = str(metrics_path)

        print(f"📁 All models and artifacts saved to {model_dir}")
        return saved_files

    def load_models(self, model_dir: str = 'models') -> None:
        """
        Load trained models and artifacts

        Args:
            model_dir: Directory containing saved models
        """
        model_dir = Path(model_dir)

        # Load models
        for model_file in model_dir.glob('*_model.joblib'):
            model_name = model_file.stem.replace('_model', '')
            self.models[model_name] = joblib.load(model_file)
            print(f"✅ Loaded {model_name} model")

        # Load scalers
        for scaler_file in model_dir.glob('*_scaler.joblib'):
            scaler_name = scaler_file.stem.replace('_scaler', '')
            self.scalers[scaler_name] = joblib.load(scaler_file)

        # Load encoders
        for encoder_file in model_dir.glob('*_encoder.joblib'):
            encoder_name = encoder_file.stem.replace('_encoder', '')
            self.encoders[encoder_name] = joblib.load(encoder_file)

        # Load evaluation metrics
        metrics_file = model_dir / 'evaluation_metrics.json'
        if metrics_file.exists():
            with open(metrics_file, 'r') as f:
                self.evaluation_metrics = json.load(f)

    def generate_comprehensive_report(self) -> Dict:
        """
        Generate comprehensive analysis report with all model results

        Returns:
            Dictionary containing complete analysis results
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'dataset_info': {
                'total_campaigns': len(self.data),
                'total_features': len(self.data.columns),
                'date_range': {
                    'start': self.data['month'].min(),
                    'end': self.data['month'].max()
                }
            },
            'model_performance': self.evaluation_metrics,
            'feature_importance': {},
            'business_insights': {}
        }

        # Add feature importance summaries
        for model_name, importance_df in self.feature_importance.items():
            report['feature_importance'][model_name] = {
                'top_5_features': importance_df.head().to_dict('records'),
                'total_features': len(importance_df)
            }

        # Business insights
        if len(self.data) > 0:
            report['business_insights'] = {
                'budget_statistics': {
                    'total_budget': float(self.data['budget_allocated'].sum()),
                    'avg_budget_per_campaign': float(self.data['budget_allocated'].mean()),
                    'budget_efficiency': float(self.data['budget_efficiency'].mean())
                },
                'performance_statistics': {
                    'avg_response_rate': float(self.data['response_rate'].mean()),
                    'avg_roi': float(self.data['roi'].mean()),
                    'positive_roi_campaigns': int((self.data['roi'] > 0).sum())
                },
                'segment_analysis': {
                    'best_performing_city': self.data.groupby('city')['roi'].mean().idxmax(),
                    'best_performing_sector': self.data.groupby('sector')['roi'].mean().idxmax(),
                    'best_campaign_type': self.data.groupby('campaign_type')['roi'].mean().idxmax()
                }
            }

        return report

    def run_complete_analysis(self) -> Dict:
        """
        Run complete ML pipeline analysis

        Returns:
            Comprehensive analysis results
        """
        print("🚀 Starting Comprehensive Budget Elasticity Analysis")
        print("=" * 60)

        # Load and prepare data
        self.load_and_prepare_data()

        # Train all models
        response_results = self.train_budget_response_model()
        elasticity_results = self.train_revenue_elasticity_model()
        roi_results = self.train_roi_optimization_model()

        # Save models
        saved_files = self.save_models()

        # Generate comprehensive report
        report = self.generate_comprehensive_report()

        # Save report
        report_path = 'budget_elasticity_analysis_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\n🎉 Complete Analysis Finished!")
        print(f"📊 Models Performance Summary:")
        print(f"   Budget Response Model - Best R²: {max([r['r2_score'] for r in response_results.values()]):.4f}")
        print(f"   Revenue Elasticity Model - Best R²: {max([r['r2_score'] for r in elasticity_results.values()]):.4f}")
        print(f"   ROI Optimization Model - Best R²: {max([r['r2_score'] for r in roi_results.values()]):.4f}")

        print(f"\n📁 Output Files:")
        for key, path in saved_files.items():
            print(f"   {key}: {path}")
        print(f"   analysis_report: {report_path}")

        return report


def main():
    """
    Main execution function for budget elasticity analysis
    """
    # Initialize analyzer
    analyzer = BudgetElasticityAnalyzer('marketing_budget_data.xlsx')

    # Run complete analysis
    results = analyzer.run_complete_analysis()

    # Display key results
    print(f"\n📈 Key Business Insights:")
    insights = results['business_insights']
    print(f"   Total Budget Analyzed: ${insights['budget_statistics']['total_budget']:,.2f}")
    print(f"   Average Campaign Budget: ${insights['budget_statistics']['avg_budget_per_campaign']:,.2f}")
    print(f"   Average Response Rate: {insights['performance_statistics']['avg_response_rate']:.2%}")
    print(f"   Average ROI: {insights['performance_statistics']['avg_roi']:.2%}")
    print(f"   Best Performing City: {insights['segment_analysis']['best_performing_city']}")
    print(f"   Best Performing Sector: {insights['segment_analysis']['best_performing_sector']}")
    print(f"   Best Campaign Type: {insights['segment_analysis']['best_campaign_type']}")


if __name__ == "__main__":
    main()
