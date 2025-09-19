#!/usr/bin/env python3
"""
Script to clean and normalize the CLIENT.xlsx data
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime

def load_column_mapping():
    """Load the column mapping from CSV"""
    mapping_path = os.path.join('data', 'column_map.csv')
    if not os.path.exists(mapping_path):
        print(f"Error: {mapping_path} not found")
        return None
    
    mapping_df = pd.read_csv(mapping_path)
    return dict(zip(mapping_df['raw_column'], mapping_df['clean_column']))

def clean_clients_data():
    """Clean and normalize the CLIENT.xlsx data"""
    
    # Load column mapping
    column_mapping = load_column_mapping()
    if column_mapping is None:
        return False
    
    # Path to the Excel file
    excel_path = os.path.join('PFE MIMI', 'CLIENT.xlsx')
    
    if not os.path.exists(excel_path):
        print(f"Error: {excel_path} not found")
        return False
    
    try:
        print("Loading CLIENT.xlsx...")
        df = pd.read_excel(excel_path)
        
        print(f"Original shape: {df.shape}")
        
        # Rename columns using mapping
        df = df.rename(columns=column_mapping)
        
        # Clean and normalize key fields
        print("Cleaning data...")
        
        # Clean city field
        if 'city' in df.columns:
            df['city'] = df['city'].fillna('UNKNOWN')
            df['city'] = df['city'].astype(str).str.upper().str.strip()
            # Standardize common city names
            city_mapping = {
                'GRAND TUNIS': 'TUNIS',
                'BEN AROUS': 'BEN_AROUS',
                'CITE MAHRAJENE': 'TUNIS'
            }
            df['city'] = df['city'].replace(city_mapping)
        
        # Clean agency field
        if 'agency' in df.columns:
            df['agency'] = df['agency'].fillna('UNKNOWN')
            df['agency'] = df['agency'].astype(str).str.upper().str.strip()
        
        # Clean sector field
        if 'sector' in df.columns:
            df['sector'] = df['sector'].fillna('UNKNOWN')
            df['sector'] = df['sector'].astype(str).str.upper().str.strip()
            # Standardize sector names
            sector_mapping = {
                'MEDICAL': 'MEDICAL',
                'TRANSPORT': 'TRANSPORT',
                'INDUSTRIE': 'INDUSTRY',
                'BTP': 'CONSTRUCTION',
                'TOURISME': 'TOURISM',
                'SERVICE': 'SERVICES'
            }
            df['sector'] = df['sector'].replace(sector_mapping)
        
        # Clean numeric fields
        numeric_fields = ['revenue', 'amount_1', 'amount_2']
        for field in numeric_fields:
            if field in df.columns:
                df[field] = pd.to_numeric(df[field], errors='coerce')
                df[field] = df[field].fillna(0)
        
        # Clean client_type
        if 'client_type' in df.columns:
            df['client_type'] = df['client_type'].fillna('UNKNOWN')
            df['client_type'] = df['client_type'].astype(str).str.upper().str.strip()
        
        # Clean status field
        if 'status' in df.columns:
            df['status'] = df['status'].fillna('UNKNOWN')
            df['status'] = df['status'].astype(str).str.upper().str.strip()
        
        # Remove rows with all key fields missing
        key_fields = ['city', 'agency', 'sector']
        existing_key_fields = [f for f in key_fields if f in df.columns]
        if existing_key_fields:
            df = df.dropna(subset=existing_key_fields, how='all')
        
        print(f"Cleaned shape: {df.shape}")
        
        # Save cleaned data
        output_path = os.path.join('data', 'clients_clean.csv')
        df.to_csv(output_path, index=False)
        print(f"Cleaned data saved to: {output_path}")
        
        # Display summary statistics
        print("\nCleaning Summary:")
        print(f"Total records: {len(df)}")
        
        if 'city' in df.columns:
            print(f"Cities: {df['city'].nunique()} unique values")
            print(f"Top cities: {df['city'].value_counts().head().to_dict()}")
        
        if 'agency' in df.columns:
            print(f"Agencies: {df['agency'].nunique()} unique values")
            print(f"Top agencies: {df['agency'].value_counts().head().to_dict()}")
        
        if 'sector' in df.columns:
            print(f"Sectors: {df['sector'].nunique()} unique values")
            print(f"Top sectors: {df['sector'].value_counts().head().to_dict()}")
        
        if 'revenue' in df.columns:
            print(f"Revenue stats: mean={df['revenue'].mean():.2f}, median={df['revenue'].median():.2f}")
        
        return True
        
    except Exception as e:
        print(f"Error cleaning data: {e}")
        return False

if __name__ == "__main__":
    success = clean_clients_data()
    if success:
        print("Data cleaning completed successfully!")
    else:
        print("Data cleaning failed!")
        sys.exit(1)
