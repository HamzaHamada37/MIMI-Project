#!/usr/bin/env python3
"""
Script to examine the CLIENT.xlsx file structure and create column mapping
"""

import pandas as pd
import os
import sys

def examine_client_data():
    """Examine the CLIENT.xlsx file and display its structure"""
    
    # Path to the Excel file
    excel_path = os.path.join('PFE MIMI', 'CLIENT.xlsx')
    
    if not os.path.exists(excel_path):
        print(f"Error: {excel_path} not found")
        return None
    
    try:
        # Read the Excel file
        print("Reading CLIENT.xlsx...")
        df = pd.read_excel(excel_path)
        
        print(f"\nDataset shape: {df.shape}")
        print(f"Columns ({len(df.columns)}):")
        for i, col in enumerate(df.columns):
            print(f"  {i+1:2d}. {col}")
        
        print(f"\nFirst 5 rows:")
        print(df.head())
        
        print(f"\nData types:")
        print(df.dtypes)
        
        print(f"\nMissing values:")
        print(df.isnull().sum())
        
        # Look for potential city, agency, sector columns
        print(f"\nLooking for key columns...")
        potential_columns = {}
        
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['city', 'ville', 'location', 'lieu']):
                potential_columns['city'] = col
            elif any(keyword in col_lower for keyword in ['agency', 'agence', 'branch', 'succursale']):
                potential_columns['agency'] = col
            elif any(keyword in col_lower for keyword in ['sector', 'secteur', 'industry', 'industrie']):
                potential_columns['sector'] = col
            elif any(keyword in col_lower for keyword in ['revenue', 'revenu', 'chiffre', 'ca']):
                potential_columns['revenue'] = col
        
        print("Potential key columns found:")
        for key, col in potential_columns.items():
            print(f"  {key}: {col}")
            if col in df.columns:
                print(f"    Unique values: {df[col].nunique()}")
                print(f"    Sample values: {df[col].dropna().unique()[:5]}")
        
        return df
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None

if __name__ == "__main__":
    examine_client_data()
