#!/usr/bin/env python3
"""
Script to aggregate clients by city×agency×sector and compute baseline budgets
"""

import pandas as pd
import numpy as np
import os
import sys

def aggregate_client_groups():
    """Aggregate clients by city×agency×sector and compute baseline budgets"""
    
    # Load cleaned data
    clean_data_path = os.path.join('data', 'clients_clean.csv')
    
    if not os.path.exists(clean_data_path):
        print(f"Error: {clean_data_path} not found. Run clean_clients.py first.")
        return False
    
    try:
        print("Loading cleaned client data...")
        df = pd.read_csv(clean_data_path)
        
        print(f"Loaded {len(df)} records")
        
        # Filter out unknown values for meaningful aggregation
        print("Filtering out unknown values...")
        df_filtered = df[
            (df['city'] != 'UNKNOWN') & 
            (df['agency'] != 'UNKNOWN') & 
            (df['sector'] != 'UNKNOWN')
        ].copy()
        
        print(f"After filtering: {len(df_filtered)} records")
        
        if len(df_filtered) == 0:
            print("Error: No valid records after filtering")
            return False
        
        # Aggregate by city×agency×sector
        print("Aggregating by city×agency×sector...")
        
        agg_df = df_filtered.groupby(['city', 'agency', 'sector']).agg({
            'client_id': 'count',  # client_count
            'revenue': ['sum', 'mean', 'std'],  # total_revenue, avg_revenue, std_revenue
            'amount_1': 'sum',  # total_amount_1
            'amount_2': 'sum'   # total_amount_2
        }).reset_index()
        
        # Flatten column names
        agg_df.columns = [
            'city', 'agency', 'sector', 'client_count', 
            'total_revenue', 'avg_revenue', 'std_revenue',
            'total_amount_1', 'total_amount_2'
        ]
        
        # Fill NaN standard deviations with 0
        agg_df['std_revenue'] = agg_df['std_revenue'].fillna(0)
        
        # Compute baseline budget using a simple heuristic
        # Baseline budget = 10% of total revenue + fixed cost per client
        print("Computing baseline budgets...")
        
        fixed_cost_per_client = 50  # Fixed marketing cost per client
        revenue_percentage = 0.10   # 10% of revenue for marketing
        
        agg_df['baseline_budget'] = (
            agg_df['total_revenue'] * revenue_percentage + 
            agg_df['client_count'] * fixed_cost_per_client
        )
        
        # Ensure minimum budget
        min_budget = 100
        agg_df['baseline_budget'] = np.maximum(agg_df['baseline_budget'], min_budget)
        
        # Add some derived metrics
        agg_df['revenue_per_client'] = agg_df['total_revenue'] / agg_df['client_count']
        agg_df['budget_per_client'] = agg_df['baseline_budget'] / agg_df['client_count']
        
        # Sort by total revenue descending
        agg_df = agg_df.sort_values('total_revenue', ascending=False)
        
        print(f"Created {len(agg_df)} aggregated groups")
        
        # Save aggregated data
        output_path = os.path.join('data', 'groups_agg_baseline.csv')
        agg_df.to_csv(output_path, index=False)
        print(f"Aggregated data saved to: {output_path}")
        
        # Display summary statistics
        print("\nAggregation Summary:")
        print(f"Total groups: {len(agg_df)}")
        print(f"Total clients: {agg_df['client_count'].sum()}")
        print(f"Total revenue: {agg_df['total_revenue'].sum():,.2f}")
        print(f"Total baseline budget: {agg_df['baseline_budget'].sum():,.2f}")
        print(f"Average clients per group: {agg_df['client_count'].mean():.1f}")
        print(f"Average revenue per group: {agg_df['total_revenue'].mean():,.2f}")
        print(f"Average baseline budget per group: {agg_df['baseline_budget'].mean():,.2f}")
        
        print("\nTop 10 groups by revenue:")
        top_groups = agg_df.head(10)[['city', 'agency', 'sector', 'client_count', 'total_revenue', 'baseline_budget']]
        print(top_groups.to_string(index=False))
        
        print("\nGroups by city:")
        city_summary = agg_df.groupby('city').agg({
            'client_count': 'sum',
            'total_revenue': 'sum',
            'baseline_budget': 'sum'
        }).sort_values('total_revenue', ascending=False)
        print(city_summary.head(10))
        
        print("\nGroups by sector:")
        sector_summary = agg_df.groupby('sector').agg({
            'client_count': 'sum',
            'total_revenue': 'sum',
            'baseline_budget': 'sum'
        }).sort_values('total_revenue', ascending=False)
        print(sector_summary.head(10))
        
        return True
        
    except Exception as e:
        print(f"Error aggregating data: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = aggregate_client_groups()
    if success:
        print("\nData aggregation completed successfully!")
    else:
        print("\nData aggregation failed!")
        sys.exit(1)
