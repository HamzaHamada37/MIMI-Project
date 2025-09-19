#!/usr/bin/env python3
"""
Flask ML API endpoints for marketing simulation
"""

from flask import Blueprint, jsonify, request
import pandas as pd
import numpy as np
import os
import json
import joblib
from datetime import datetime
import traceback

# Create blueprint
ml_bp = Blueprint('ml', __name__, url_prefix='/api/ml')

# Global variables for loaded models and data
_model_pipeline = None
_groups_data = None
_model_metadata = None

def load_ml_artifacts():
    """Load ML model artifacts and data"""
    global _model_pipeline, _groups_data, _model_metadata
    
    try:
        # Load model pipeline
        pipeline_path = os.path.join('models', 'full_pipeline.joblib')
        if os.path.exists(pipeline_path):
            _model_pipeline = joblib.load(pipeline_path)
            print("ML pipeline loaded successfully")
        else:
            print(f"Warning: {pipeline_path} not found")
        
        # Load groups data
        groups_path = os.path.join('data', 'groups_agg_baseline.csv')
        if os.path.exists(groups_path):
            _groups_data = pd.read_csv(groups_path)
            print(f"Groups data loaded: {len(_groups_data)} groups")
        else:
            print(f"Warning: {groups_path} not found")
        
        # Load model metadata
        metadata_path = os.path.join('models', 'model_metadata.json')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                _model_metadata = json.load(f)
            print("Model metadata loaded successfully")
        else:
            print(f"Warning: {metadata_path} not found")
            
        return True
    except Exception as e:
        print(f"Error loading ML artifacts: {e}")
        return False

def create_features_for_prediction(df):
    """Create features for prediction (same as training)"""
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

@ml_bp.route('/groups', methods=['GET'])
def get_groups():
    """Get all marketing groups with baseline data"""
    try:
        if _groups_data is None:
            return jsonify({'error': 'Groups data not loaded'}), 500
        
        # Convert to JSON-serializable format
        groups_json = _groups_data.to_dict('records')
        
        # Add summary statistics
        summary = {
            'total_groups': len(_groups_data),
            'total_clients': int(_groups_data['client_count'].sum()),
            'total_revenue': float(_groups_data['total_revenue'].sum()),
            'total_baseline_budget': float(_groups_data['baseline_budget'].sum()),
            'cities': sorted(_groups_data['city'].unique().tolist()),
            'agencies': sorted(_groups_data['agency'].unique().tolist()),
            'sectors': sorted(_groups_data['sector'].unique().tolist())
        }
        
        return jsonify({
            'groups': groups_json,
            'summary': summary,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/simulate', methods=['POST'])
def simulate_marketing():
    """Simulate marketing budget adjustments and predict revenue"""
    try:
        if _model_pipeline is None or _groups_data is None:
            return jsonify({'error': 'ML artifacts not loaded'}), 500
        
        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        adjustments = data.get('adjustments', [])
        margin = data.get('margin', 0.20)  # Default 20% profit margin
        
        # Create a copy of groups data for simulation
        sim_data = _groups_data.copy()
        
        # Apply budget adjustments
        for adj in adjustments:
            city = adj.get('city')
            agency = adj.get('agency')
            sector = adj.get('sector')
            multiplier = adj.get('budget_multiplier', 1.0)
            
            # Find matching groups
            mask = (
                (sim_data['city'] == city) & 
                (sim_data['agency'] == agency) & 
                (sim_data['sector'] == sector)
            )
            
            if mask.any():
                # Update baseline budget
                sim_data.loc[mask, 'baseline_budget'] *= multiplier
        
        # Create features for prediction
        sim_data_features = create_features_for_prediction(sim_data)
        
        # Prepare features for model prediction
        categorical_features = ['city', 'agency', 'sector', 'client_size_category', 'revenue_category']
        numerical_features = ['client_count', 'baseline_budget', 'avg_revenue', 'std_revenue', 
                            'total_amount_1', 'total_amount_2', 'revenue_per_client', 'budget_efficiency']
        
        all_features = categorical_features + numerical_features
        
        # Filter features that exist
        available_features = [f for f in all_features if f in sim_data_features.columns]
        X_sim = sim_data_features[available_features].copy()
        
        # Handle missing values and convert categorical columns to string
        for col in categorical_features:
            if col in X_sim.columns:
                X_sim[col] = X_sim[col].astype(str)
                X_sim[col] = X_sim[col].replace('nan', 'unknown')
                X_sim[col] = X_sim[col].fillna('unknown')
        
        for col in numerical_features:
            if col in X_sim.columns:
                X_sim[col] = X_sim[col].fillna(X_sim[col].median())
        
        # Make predictions
        predicted_revenue = _model_pipeline.predict(X_sim)
        
        # Calculate results for each group
        results = []
        for i, row in sim_data.iterrows():
            pred_revenue = float(predicted_revenue[i])
            new_budget = float(row['baseline_budget'])
            pred_profit = pred_revenue * margin - new_budget
            
            # Calculate delta from original
            original_revenue = float(row['total_revenue'])
            original_budget = float(_groups_data.loc[i, 'baseline_budget'])
            original_profit = original_revenue * margin - original_budget
            delta_profit = pred_profit - original_profit
            
            result = {
                'city': row['city'],
                'agency': row['agency'],
                'sector': row['sector'],
                'client_count': int(row['client_count']),
                'total_revenue': original_revenue,
                'baseline_budget': original_budget,
                'new_budget': new_budget,
                'pred_revenue': pred_revenue,
                'pred_profit': pred_profit,
                'delta_profit': delta_profit
            }
            results.append(result)
        
        # Calculate summary
        summary = {
            'total_new_budget': sum(r['new_budget'] for r in results),
            'total_pred_revenue': sum(r['pred_revenue'] for r in results),
            'total_pred_profit': sum(r['pred_profit'] for r in results),
            'total_delta_profit': sum(r['delta_profit'] for r in results),
            'margin_used': margin,
            'adjustments_applied': len(adjustments)
        }
        
        return jsonify({
            'groups': results,
            'summary': summary,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Simulation error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/model-info', methods=['GET'])
def get_model_info():
    """Get model information and metadata"""
    try:
        if _model_metadata is None:
            return jsonify({'error': 'Model metadata not loaded'}), 500
        
        return jsonify({
            'metadata': _model_metadata,
            'status': 'loaded',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Initialize ML artifacts when blueprint is imported
load_ml_artifacts()
