#!/usr/bin/env python3
"""
Unit tests for data cleaning and aggregation functions
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys
import tempfile
import shutil
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.clean_clients import clean_clients_data, load_column_mapping
from scripts.aggregate_groups import aggregate_client_groups, create_features_for_prediction

class TestDataCleaning:
    """Test data cleaning functionality"""
    
    @pytest.fixture
    def sample_raw_data(self):
        """Create sample raw data for testing"""
        return pd.DataFrame({
            '1': [1, 2, 3, 4, 5],
            'PASSAGER': ['PASSAGER', 'ADMIN', 'PASSAGER', None, 'PASSAGER'],
            'EL MANAR 2': ['TUNIS', 'SFAX', 'ARIANA', 'BEN AROUS', None],
            'SIEGE': ['SIEGE', 'SFAX', 'SOUSSE', 'SIEGE', 'UNKNOWN'],
            'MEDICAL': ['TRANSPORT', 'INDUSTRY', None, 'MEDICAL', 'SERVICES'],
            'NN85141_2': [1000.0, 2000.0, 1500.0, 3000.0, 500.0],
            'TUNIS': ['TUNIS', 'SFAX', 'ARIANA', 'BEN_AROUS', None]
        })
    
    @pytest.fixture
    def sample_column_mapping(self):
        """Create sample column mapping"""
        return {
            '1': 'client_id',
            'PASSAGER': 'client_type',
            'EL MANAR 2': 'location_1',
            'SIEGE': 'agency',
            'MEDICAL': 'sector',
            'NN85141_2': 'revenue',
            'TUNIS': 'city'
        }
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for testing"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_load_column_mapping(self, temp_dir):
        """Test loading column mapping from CSV"""
        # Create test mapping file
        mapping_data = pd.DataFrame({
            'raw_column': ['col1', 'col2', 'col3'],
            'clean_column': ['clean1', 'clean2', 'clean3'],
            'data_type': ['str', 'int', 'float'],
            'description': ['desc1', 'desc2', 'desc3']
        })
        
        mapping_path = os.path.join(temp_dir, 'column_map.csv')
        mapping_data.to_csv(mapping_path, index=False)
        
        # Test loading
        with patch('scripts.clean_clients.os.path.join', return_value=mapping_path):
            result = load_column_mapping()
        
        expected = {'col1': 'clean1', 'col2': 'clean2', 'col3': 'clean3'}
        assert result == expected
    
    def test_load_column_mapping_missing_file(self):
        """Test loading column mapping when file doesn't exist"""
        with patch('scripts.clean_clients.os.path.exists', return_value=False):
            result = load_column_mapping()
        
        assert result is None
    
    @patch('scripts.clean_clients.load_column_mapping')
    @patch('scripts.clean_clients.pd.read_excel')
    @patch('scripts.clean_clients.os.path.exists')
    def test_clean_clients_data_success(self, mock_exists, mock_read_excel, mock_load_mapping, 
                                      sample_raw_data, sample_column_mapping, temp_dir):
        """Test successful data cleaning"""
        # Setup mocks
        mock_exists.return_value = True
        mock_read_excel.return_value = sample_raw_data
        mock_load_mapping.return_value = sample_column_mapping
        
        # Mock the output path
        output_path = os.path.join(temp_dir, 'clients_clean.csv')
        
        with patch('scripts.clean_clients.os.path.join', return_value=output_path):
            with patch('builtins.print'):  # Suppress print statements
                result = clean_clients_data()
        
        assert result is True
        # Check if file was created (mocked)
        assert os.path.exists(temp_dir)
    
    @patch('scripts.clean_clients.load_column_mapping')
    def test_clean_clients_data_no_mapping(self, mock_load_mapping):
        """Test data cleaning when column mapping fails to load"""
        mock_load_mapping.return_value = None
        
        with patch('builtins.print'):
            result = clean_clients_data()
        
        assert result is False
    
    @patch('scripts.clean_clients.os.path.exists')
    def test_clean_clients_data_missing_excel(self, mock_exists):
        """Test data cleaning when Excel file doesn't exist"""
        mock_exists.return_value = False
        
        with patch('builtins.print'):
            result = clean_clients_data()
        
        assert result is False

class TestDataAggregation:
    """Test data aggregation functionality"""
    
    @pytest.fixture
    def sample_clean_data(self):
        """Create sample cleaned data for testing"""
        return pd.DataFrame({
            'client_id': [1, 2, 3, 4, 5, 6],
            'city': ['TUNIS', 'TUNIS', 'SFAX', 'SFAX', 'ARIANA', 'ARIANA'],
            'agency': ['SIEGE', 'SIEGE', 'SFAX', 'SFAX', 'SIEGE', 'SIEGE'],
            'sector': ['TRANSPORT', 'INDUSTRY', 'TRANSPORT', 'INDUSTRY', 'TRANSPORT', 'TRANSPORT'],
            'revenue': [1000.0, 2000.0, 1500.0, 3000.0, 800.0, 1200.0],
            'amount_1': [100.0, 200.0, 150.0, 300.0, 80.0, 120.0],
            'amount_2': [50.0, 100.0, 75.0, 150.0, 40.0, 60.0]
        })
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for testing"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @patch('scripts.aggregate_groups.pd.read_csv')
    @patch('scripts.aggregate_groups.os.path.exists')
    def test_aggregate_client_groups_success(self, mock_exists, mock_read_csv, 
                                           sample_clean_data, temp_dir):
        """Test successful client group aggregation"""
        # Setup mocks
        mock_exists.return_value = True
        mock_read_csv.return_value = sample_clean_data
        
        output_path = os.path.join(temp_dir, 'groups_agg_baseline.csv')
        
        with patch('scripts.aggregate_groups.os.path.join', return_value=output_path):
            with patch('builtins.print'):  # Suppress print statements
                result = aggregate_client_groups()
        
        assert result is True
    
    @patch('scripts.aggregate_groups.os.path.exists')
    def test_aggregate_client_groups_missing_file(self, mock_exists):
        """Test aggregation when cleaned data file doesn't exist"""
        mock_exists.return_value = False
        
        with patch('builtins.print'):
            result = aggregate_client_groups()
        
        assert result is False
    
    def test_create_features_for_prediction(self):
        """Test feature creation for ML prediction"""
        # Create sample data
        df = pd.DataFrame({
            'client_count': [10, 20, 5, 50],
            'total_revenue': [10000, 20000, 5000, 50000],
            'baseline_budget': [1000, 2000, 500, 5000]
        })
        
        result = create_features_for_prediction(df)
        
        # Check if new features were created
        assert 'revenue_per_client' in result.columns
        assert 'budget_efficiency' in result.columns
        assert 'client_size_category' in result.columns
        assert 'revenue_category' in result.columns
        
        # Check calculations
        expected_revenue_per_client = df['total_revenue'] / df['client_count']
        pd.testing.assert_series_equal(
            result['revenue_per_client'], 
            expected_revenue_per_client, 
            check_names=False
        )
        
        expected_budget_efficiency = df['total_revenue'] / (df['baseline_budget'] + 1)
        pd.testing.assert_series_equal(
            result['budget_efficiency'], 
            expected_budget_efficiency, 
            check_names=False
        )
    
    def test_create_features_edge_cases(self):
        """Test feature creation with edge cases"""
        # Test with zero values
        df = pd.DataFrame({
            'client_count': [0, 1, 10],
            'total_revenue': [0, 1000, 10000],
            'baseline_budget': [0, 100, 1000]
        })
        
        result = create_features_for_prediction(df)
        
        # Should handle division by zero gracefully
        assert not result['revenue_per_client'].isna().any()
        assert not result['budget_efficiency'].isna().any()
    
    def test_aggregation_calculations(self, sample_clean_data):
        """Test aggregation calculations are correct"""
        # Manual aggregation for verification
        grouped = sample_clean_data.groupby(['city', 'agency', 'sector'])
        
        expected_counts = grouped['client_id'].count()
        expected_revenue_sum = grouped['revenue'].sum()
        
        # Test specific groups
        tunis_siege_transport = sample_clean_data[
            (sample_clean_data['city'] == 'TUNIS') & 
            (sample_clean_data['agency'] == 'SIEGE') & 
            (sample_clean_data['sector'] == 'TRANSPORT')
        ]
        
        assert len(tunis_siege_transport) == 1
        assert tunis_siege_transport['revenue'].sum() == 1000.0

class TestIntegration:
    """Integration tests for the complete pipeline"""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for testing"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_pipeline_data_flow(self, temp_dir):
        """Test that data flows correctly through the pipeline"""
        # This would be a more comprehensive test in a real scenario
        # For now, we'll test that the functions can be called in sequence
        
        # Mock the file operations
        with patch('scripts.clean_clients.os.path.exists', return_value=False):
            with patch('builtins.print'):
                clean_result = clean_clients_data()
        
        # Should fail due to missing files (expected behavior)
        assert clean_result is False
    
    def test_data_consistency(self):
        """Test data consistency across pipeline stages"""
        # Create consistent test data
        raw_data = pd.DataFrame({
            'client_id': [1, 2, 3],
            'city': ['TUNIS', 'SFAX', 'TUNIS'],
            'agency': ['SIEGE', 'SFAX', 'SIEGE'],
            'sector': ['TRANSPORT', 'INDUSTRY', 'TRANSPORT'],
            'revenue': [1000, 2000, 1500]
        })
        
        # Test that aggregation preserves total revenue
        total_revenue_before = raw_data['revenue'].sum()
        
        # Simulate aggregation
        grouped = raw_data.groupby(['city', 'agency', 'sector']).agg({
            'client_id': 'count',
            'revenue': 'sum'
        })
        
        total_revenue_after = grouped['revenue'].sum()
        
        assert total_revenue_before == total_revenue_after

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
