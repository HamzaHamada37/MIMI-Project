#!/usr/bin/env python3
"""
Synthetic Campaign Data Generator for MIMI Campaign Propensity & Simulator

This script generates realistic campaign exposure data with client demographics,
campaign details, and response outcomes for training propensity models.

Author: MIMI Development Team
Date: 2024
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os
import sys

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)

def generate_campaign_data(n_records=25000, output_path="data/synthetic_campaigns.csv"):
    """
    Generate synthetic campaign exposure data with realistic patterns
    
    Args:
        n_records (int): Number of records to generate (10k-50k)
        output_path (str): Path to save the CSV file
    
    Returns:
        pd.DataFrame: Generated campaign data
    """
    print(f"🚀 Generating {n_records:,} synthetic campaign records...")
    
    # Define realistic data distributions based on Tunisian market
    cities = {
        'TUNIS': 0.25, 'SFAX': 0.15, 'SOUSSE': 0.12, 'ARIANA': 0.10,
        'BEN AROUS': 0.08, 'NABEUL': 0.07, 'BIZERTE': 0.06, 'GABES': 0.05,
        'KAIROUAN': 0.04, 'MONASTIR': 0.04, 'MEDENINE': 0.04
    }
    
    agencies = {
        'SIEGE': 0.20, 'TUNIS_CENTRE': 0.15, 'SFAX_VILLE': 0.12,
        'SOUSSE_CENTRE': 0.10, 'ARIANA_VILLE': 0.08, 'NABEUL_CENTRE': 0.07,
        'BIZERTE_VILLE': 0.06, 'GABES_CENTRE': 0.05, 'KAIROUAN_VILLE': 0.05,
        'MONASTIR_CENTRE': 0.04, 'MEDENINE_VILLE': 0.04, 'AUTRES': 0.04
    }
    
    sectors = {
        'SERVICES': 0.25, 'COMMERCE': 0.20, 'INDUSTRIE': 0.15,
        'TRANSPORT': 0.12, 'MEDICAL': 0.10, 'EDUCATION': 0.08,
        'AGRICULTURE': 0.06, 'TOURISME': 0.04
    }
    
    age_groups = ['18-30', '31-45', '46-60', '60+']
    client_segments = ['Premium', 'Gold', 'Silver', 'Standard', 'Basic']
    
    campaign_channels = {
        'digital_search': {'base_rate': 0.025, 'budget_sensitivity': 0.04},
        'social': {'base_rate': 0.020, 'budget_sensitivity': 0.035},
        'email': {'base_rate': 0.010, 'budget_sensitivity': 0.025},
        'branch_promo': {'base_rate': 0.014, 'budget_sensitivity': 0.030},
        'events': {'base_rate': 0.008, 'budget_sensitivity': 0.020}
    }
    
    # Generate base data
    data = []
    
    for i in range(n_records):
        if i % 5000 == 0:
            print(f"  Generated {i:,} records...")
        
        # Client demographics
        client_id = f"CLIENT_{i+1:06d}"
        city = np.random.choice(list(cities.keys()), p=list(cities.values()))
        agency = np.random.choice(list(agencies.keys()), p=list(agencies.values()))
        sector = np.random.choice(list(sectors.keys()), p=list(sectors.values()))
        
        # Age group with realistic distribution
        age_group = np.random.choice(age_groups, p=[0.30, 0.35, 0.25, 0.10])
        
        # Tenure and financial metrics (correlated with age)
        if age_group == '18-30':
            tenure_years = max(0.5, np.random.gamma(2, 1.5))
            base_balance = np.random.lognormal(8.5, 0.8)  # Lower balance for young clients
        elif age_group == '31-45':
            tenure_years = max(1, np.random.gamma(3, 2))
            base_balance = np.random.lognormal(9.2, 0.7)  # Higher balance for prime age
        elif age_group == '46-60':
            tenure_years = max(2, np.random.gamma(4, 2.5))
            base_balance = np.random.lognormal(9.5, 0.6)  # Peak earning years
        else:  # 60+
            tenure_years = max(3, np.random.gamma(5, 3))
            base_balance = np.random.lognormal(9.0, 0.8)  # Retirement, varied balance
        
        balance_TND = max(100, base_balance)
        
        # Transaction count (correlated with balance and age)
        tx_multiplier = min(3, balance_TND / 5000)
        tx_count_12m = max(1, int(np.random.poisson(12 * tx_multiplier)))
        
        # Client segment based on balance and tenure
        if balance_TND > 50000 and tenure_years > 5:
            segment_probs = [0.4, 0.3, 0.2, 0.08, 0.02]  # Premium likely
        elif balance_TND > 20000 and tenure_years > 2:
            segment_probs = [0.15, 0.35, 0.3, 0.15, 0.05]  # Gold likely
        elif balance_TND > 10000:
            segment_probs = [0.05, 0.2, 0.4, 0.25, 0.1]  # Silver likely
        elif balance_TND > 5000:
            segment_probs = [0.02, 0.08, 0.2, 0.5, 0.2]  # Standard likely
        else:
            segment_probs = [0.01, 0.04, 0.1, 0.3, 0.55]  # Basic likely
        
        client_segment = np.random.choice(client_segments, p=segment_probs)
        
        # Market potential score (0-100)
        segment_multiplier = {'Premium': 1.5, 'Gold': 1.3, 'Silver': 1.1, 'Standard': 1.0, 'Basic': 0.8}
        city_multiplier = {'TUNIS': 1.2, 'SFAX': 1.1, 'SOUSSE': 1.05}.get(city, 1.0)
        
        market_potential_score = min(100, max(10, 
            50 + np.random.normal(0, 15) * segment_multiplier[client_segment] * city_multiplier))
        
        # Campaign details
        campaign_id = f"CAMP_{np.random.randint(1, 500):03d}"
        campaign_channel = np.random.choice(list(campaign_channels.keys()))
        
        # Campaign budget with realistic distribution
        campaign_budget_TND = max(500, np.random.lognormal(7.5, 0.6))
        
        # Exposure date (last 18 months)
        start_date = datetime.now() - timedelta(days=540)
        exposure_date = start_date + timedelta(days=np.random.randint(0, 540))
        
        # Response calculation with sophisticated logic
        channel_info = campaign_channels[campaign_channel]
        base_response_rate = channel_info['base_rate']
        budget_sensitivity = channel_info['budget_sensitivity']
        
        # Budget elasticity (sigmoid function)
        budget_effect = 1 / (1 + np.exp(-budget_sensitivity * (np.log(campaign_budget_TND) - 8)))
        
        # Client propensity factors
        segment_effect = {'Premium': 1.8, 'Gold': 1.5, 'Silver': 1.2, 'Standard': 1.0, 'Basic': 0.7}[client_segment]
        tenure_effect = min(1.5, 1 + (tenure_years - 1) * 0.1)
        balance_effect = min(1.4, 1 + np.log(balance_TND / 5000) * 0.1) if balance_TND > 5000 else 0.9
        activity_effect = min(1.3, 1 + (tx_count_12m - 12) * 0.01) if tx_count_12m > 12 else 1.0
        potential_effect = market_potential_score / 100
        
        # Seasonal effect
        month = exposure_date.month
        seasonal_effect = 1.2 if month in [11, 12, 1] else (1.1 if month in [3, 4, 9, 10] else 1.0)
        
        # Final response probability
        response_prob = (base_response_rate * budget_effect * segment_effect * 
                        tenure_effect * balance_effect * activity_effect * 
                        potential_effect * seasonal_effect)
        
        response_prob = min(0.35, max(0.001, response_prob))  # Cap between 0.1% and 35%
        
        # Generate response
        response = 1 if np.random.random() < response_prob else 0
        
        # Response value (if responded)
        if response == 1:
            # Value correlated with client segment and campaign budget
            base_value = campaign_budget_TND * np.random.uniform(0.8, 2.5)
            segment_value_mult = {'Premium': 2.0, 'Gold': 1.6, 'Silver': 1.3, 'Standard': 1.0, 'Basic': 0.7}
            response_value_TND = base_value * segment_value_mult[client_segment] * np.random.uniform(0.7, 1.4)
        else:
            response_value_TND = 0.0
        
        # Append record
        data.append({
            'client_id': client_id,
            'city': city,
            'agency': agency,
            'sector': sector,
            'age_group': age_group,
            'tenure_years': round(tenure_years, 1),
            'balance_TND': round(balance_TND, 2),
            'tx_count_12m': tx_count_12m,
            'client_segment': client_segment,
            'market_potential_score': round(market_potential_score, 1),
            'campaign_id': campaign_id,
            'campaign_channel': campaign_channel,
            'campaign_budget_TND': round(campaign_budget_TND, 2),
            'exposure_date': exposure_date.strftime('%Y-%m-%d'),
            'response': response,
            'response_value_TND': round(response_value_TND, 2)
        })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    
    # Generate summary statistics
    print(f"\n✅ Generated {len(df):,} campaign records")
    print(f"📁 Saved to: {output_path}")
    print(f"\n📊 Summary Statistics:")
    print(f"   Response Rate: {df['response'].mean():.2%}")
    print(f"   Avg Campaign Budget: {df['campaign_budget_TND'].mean():,.0f} TND")
    print(f"   Avg Response Value: {df[df['response']==1]['response_value_TND'].mean():,.0f} TND")
    print(f"   Date Range: {df['exposure_date'].min()} to {df['exposure_date'].max()}")
    print(f"   Cities: {df['city'].nunique()}")
    print(f"   Campaigns: {df['campaign_id'].nunique()}")
    print(f"   Channels: {', '.join(df['campaign_channel'].unique())}")
    
    return df

if __name__ == "__main__":
    # Parse command line arguments
    n_records = 25000
    if len(sys.argv) > 1:
        try:
            n_records = int(sys.argv[1])
            if n_records < 10000 or n_records > 50000:
                print("⚠️  Warning: Recommended range is 10,000-50,000 records")
        except ValueError:
            print("❌ Invalid number of records. Using default: 25,000")
    
    # Generate data
    df = generate_campaign_data(n_records)
    
    print(f"\n🎉 Campaign data generation complete!")
    print(f"   Use this data to train the propensity model with:")
    print(f"   python scripts/train_propensity_model.py")
