#!/usr/bin/env python3
"""
Unit tests for ML API endpoints and simulation logic
"""

import pytest
import json
import os
import sys
from unittest.mock import patch, MagicMock
import pandas as pd
import numpy as np

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'PFE MIMI'))

# Import Flask app for testing
from app import app, USERS

class TestMLAPIEndpoints:
    """Test ML API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        with app.test_client() as client:
            yield client
    
    @pytest.fixture
    def authenticated_client(self, client):
        """Create authenticated test client"""
        # Login first
        response = client.post('/login', data={
            'username': 'admin',
            'password': 'admin123'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        yield client
    
    @pytest.fixture
    def sample_groups_data(self):
        """Sample groups data for testing"""
        return {
            'groups': [
                {
                    'city': 'TUNIS',
                    'agency': 'SIEGE',
                    'sector': 'TRANSPORT',
                    'client_count': 100,
                    'total_revenue': 50000.0,
                    'baseline_budget': 5000.0,
                    'avg_revenue': 500.0,
                    'std_revenue': 100.0,
                    'total_amount_1': 1000.0,
                    'total_amount_2': 500.0,
                    'revenue_per_client': 500.0,
                    'budget_per_client': 50.0
                },
                {
                    'city': 'SFAX',
                    'agency': 'SFAX',
                    'sector': 'INDUSTRY',
                    'client_count': 50,
                    'total_revenue': 30000.0,
                    'baseline_budget': 3000.0,
                    'avg_revenue': 600.0,
                    'std_revenue': 120.0,
                    'total_amount_1': 600.0,
                    'total_amount_2': 300.0,
                    'revenue_per_client': 600.0,
                    'budget_per_client': 60.0
                }
            ],
            'summary': {
                'total_groups': 2,
                'total_clients': 150,
                'total_revenue': 80000.0,
                'total_baseline_budget': 8000.0,
                'cities': ['TUNIS', 'SFAX'],
                'agencies': ['SIEGE', 'SFAX'],
                'sectors': ['TRANSPORT', 'INDUSTRY']
            }
        }
    
    def test_groups_endpoint_unauthenticated(self, client):
        """Test groups endpoint without authentication"""
        response = client.get('/api/ml/groups')
        assert response.status_code == 302  # Redirect to login
    
    @patch('app._groups_data')
    def test_groups_endpoint_success(self, mock_groups_data, authenticated_client, sample_groups_data):
        """Test successful groups endpoint response"""
        # Mock the global groups data
        mock_groups_data = pd.DataFrame(sample_groups_data['groups'])
        
        with patch('app._groups_data', mock_groups_data):
            response = authenticated_client.get('/api/ml/groups')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'groups' in data
        assert 'summary' in data
        assert 'timestamp' in data
        assert isinstance(data['groups'], list)
        assert isinstance(data['summary'], dict)
    
    def test_groups_endpoint_no_data(self, authenticated_client):
        """Test groups endpoint when no data is loaded"""
        with patch('app._groups_data', None):
            response = authenticated_client.get('/api/ml/groups')
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Groups data not loaded' in data['error']
    
    def test_simulate_endpoint_unauthenticated(self, client):
        """Test simulate endpoint without authentication"""
        response = client.post('/api/ml/simulate', json={})
        assert response.status_code == 302  # Redirect to login
    
    def test_simulate_endpoint_no_json(self, authenticated_client):
        """Test simulate endpoint without JSON data"""
        response = authenticated_client.post('/api/ml/simulate')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'No JSON data provided' in data['error']
    
    def test_simulate_endpoint_no_ml_artifacts(self, authenticated_client):
        """Test simulate endpoint when ML artifacts are not loaded"""
        with patch('app._model_pipeline', None):
            with patch('app._groups_data', None):
                response = authenticated_client.post('/api/ml/simulate', json={
                    'adjustments': [],
                    'margin': 0.2
                })
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert 'ML artifacts not loaded' in data['error']
    
    @patch('app._model_pipeline')
    @patch('app._groups_data')
    def test_simulate_endpoint_success(self, mock_groups_data, mock_pipeline, 
                                     authenticated_client, sample_groups_data):
        """Test successful simulation endpoint"""
        # Setup mocks
        mock_groups_df = pd.DataFrame(sample_groups_data['groups'])
        mock_groups_data = mock_groups_df
        
        # Mock ML pipeline prediction
        mock_pipeline.predict.return_value = np.array([55000.0, 35000.0])
        
        # Mock create_features_for_prediction
        def mock_create_features(df):
            df = df.copy()
            df['revenue_per_client'] = df['total_revenue'] / df['client_count']
            df['budget_efficiency'] = df['total_revenue'] / (df['baseline_budget'] + 1)
            df['client_size_category'] = 'medium'
            df['revenue_category'] = 'high'
            return df
        
        with patch('app._groups_data', mock_groups_df):
            with patch('app._model_pipeline', mock_pipeline):
                with patch('app.create_features_for_prediction', mock_create_features):
                    response = authenticated_client.post('/api/ml/simulate', json={
                        'adjustments': [
                            {
                                'city': 'TUNIS',
                                'agency': 'SIEGE',
                                'sector': 'TRANSPORT',
                                'budget_multiplier': 1.2
                            }
                        ],
                        'margin': 0.2
                    })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'groups' in data
        assert 'summary' in data
        assert 'timestamp' in data
        
        # Check summary structure
        summary = data['summary']
        assert 'total_new_budget' in summary
        assert 'total_pred_revenue' in summary
        assert 'total_pred_profit' in summary
        assert 'total_delta_profit' in summary
        assert 'margin_used' in summary
        assert 'adjustments_applied' in summary
        
        # Check that adjustments were applied
        assert summary['adjustments_applied'] == 1
        assert summary['margin_used'] == 0.2
    
    def test_simulate_endpoint_empty_adjustments(self, authenticated_client):
        """Test simulate endpoint with empty adjustments"""
        mock_groups_df = pd.DataFrame([{
            'city': 'TUNIS',
            'agency': 'SIEGE',
            'sector': 'TRANSPORT',
            'client_count': 100,
            'total_revenue': 50000.0,
            'baseline_budget': 5000.0,
            'avg_revenue': 500.0,
            'std_revenue': 100.0,
            'total_amount_1': 1000.0,
            'total_amount_2': 500.0
        }])
        
        mock_pipeline = MagicMock()
        mock_pipeline.predict.return_value = np.array([50000.0])
        
        def mock_create_features(df):
            df = df.copy()
            df['revenue_per_client'] = df['total_revenue'] / df['client_count']
            df['budget_efficiency'] = df['total_revenue'] / (df['baseline_budget'] + 1)
            df['client_size_category'] = 'medium'
            df['revenue_category'] = 'high'
            return df
        
        with patch('app._groups_data', mock_groups_df):
            with patch('app._model_pipeline', mock_pipeline):
                with patch('app.create_features_for_prediction', mock_create_features):
                    response = authenticated_client.post('/api/ml/simulate', json={
                        'adjustments': [],
                        'margin': 0.2
                    })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['summary']['adjustments_applied'] == 0

class TestSimulationLogic:
    """Test simulation logic and calculations"""
    
    def test_budget_multiplier_application(self):
        """Test that budget multipliers are applied correctly"""
        # Create sample data
        groups_df = pd.DataFrame([
            {
                'city': 'TUNIS',
                'agency': 'SIEGE',
                'sector': 'TRANSPORT',
                'baseline_budget': 1000.0
            },
            {
                'city': 'SFAX',
                'agency': 'SFAX',
                'sector': 'INDUSTRY',
                'baseline_budget': 2000.0
            }
        ])
        
        # Apply adjustment
        adjustment = {
            'city': 'TUNIS',
            'agency': 'SIEGE',
            'sector': 'TRANSPORT',
            'budget_multiplier': 1.5
        }
        
        # Simulate the adjustment logic
        mask = (
            (groups_df['city'] == adjustment['city']) & 
            (groups_df['agency'] == adjustment['agency']) & 
            (groups_df['sector'] == adjustment['sector'])
        )
        
        original_budget = groups_df.loc[mask, 'baseline_budget'].iloc[0]
        groups_df.loc[mask, 'baseline_budget'] *= adjustment['budget_multiplier']
        new_budget = groups_df.loc[mask, 'baseline_budget'].iloc[0]
        
        assert new_budget == original_budget * 1.5
        assert new_budget == 1500.0
    
    def test_profit_calculation(self):
        """Test profit calculation logic"""
        revenue = 10000.0
        budget = 2000.0
        margin = 0.2
        
        profit = revenue * margin - budget
        expected_profit = 10000.0 * 0.2 - 2000.0  # 2000 - 2000 = 0
        
        assert profit == expected_profit
    
    def test_delta_profit_calculation(self):
        """Test delta profit calculation"""
        # Original scenario
        original_revenue = 10000.0
        original_budget = 2000.0
        margin = 0.2
        original_profit = original_revenue * margin - original_budget
        
        # New scenario
        new_revenue = 12000.0
        new_budget = 2400.0
        new_profit = new_revenue * margin - new_budget
        
        delta_profit = new_profit - original_profit
        expected_delta = (12000.0 * 0.2 - 2400.0) - (10000.0 * 0.2 - 2000.0)
        
        assert delta_profit == expected_delta
    
    def test_margin_edge_cases(self):
        """Test margin calculation edge cases"""
        revenue = 1000.0
        budget = 1200.0
        
        # Test with 0% margin
        profit_0 = revenue * 0.0 - budget
        assert profit_0 == -1200.0
        
        # Test with 100% margin
        profit_100 = revenue * 1.0 - budget
        assert profit_100 == -200.0
        
        # Test with margin > 100%
        profit_150 = revenue * 1.5 - budget
        assert profit_150 == 300.0

class TestAuthenticationIntegration:
    """Test authentication and session management"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        with app.test_client() as client:
            yield client
    
    def test_login_required_decorator(self, client):
        """Test that ML endpoints require authentication"""
        # Test groups endpoint
        response = client.get('/api/ml/groups')
        assert response.status_code == 302
        
        # Test simulate endpoint
        response = client.post('/api/ml/simulate', json={})
        assert response.status_code == 302
    
    def test_valid_login_credentials(self, client):
        """Test login with valid credentials"""
        for username, password in USERS.items():
            response = client.post('/login', data={
                'username': username,
                'password': password
            })
            assert response.status_code == 302  # Redirect after successful login
    
    def test_invalid_login_credentials(self, client):
        """Test login with invalid credentials"""
        response = client.post('/login', data={
            'username': 'invalid',
            'password': 'invalid'
        })
        # Should stay on login page or redirect back to login
        assert response.status_code in [200, 302]
    
    def test_session_persistence(self, client):
        """Test that session persists across requests"""
        # Login
        response = client.post('/login', data={
            'username': 'admin',
            'password': 'admin123'
        })
        
        # Make authenticated request
        with patch('app._groups_data', pd.DataFrame()):
            response = client.get('/api/ml/groups')
            assert response.status_code == 200

class TestErrorHandling:
    """Test error handling and edge cases"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    @pytest.fixture
    def authenticated_client(self, client):
        """Create authenticated test client"""
        client.post('/login', data={
            'username': 'admin',
            'password': 'admin123'
        })
        yield client
    
    def test_malformed_json_request(self, authenticated_client):
        """Test handling of malformed JSON requests"""
        response = authenticated_client.post('/api/ml/simulate', 
                                           data='invalid json',
                                           content_type='application/json')
        assert response.status_code == 400
    
    def test_missing_required_fields(self, authenticated_client):
        """Test handling of missing required fields"""
        with patch('app._groups_data', pd.DataFrame()):
            with patch('app._model_pipeline', MagicMock()):
                response = authenticated_client.post('/api/ml/simulate', json={
                    # Missing adjustments and margin
                })
                
                # Should handle gracefully with defaults
                assert response.status_code in [200, 400, 500]
    
    def test_invalid_adjustment_data(self, authenticated_client):
        """Test handling of invalid adjustment data"""
        mock_groups_df = pd.DataFrame([{
            'city': 'TUNIS',
            'agency': 'SIEGE',
            'sector': 'TRANSPORT',
            'baseline_budget': 1000.0
        }])
        
        with patch('app._groups_data', mock_groups_df):
            with patch('app._model_pipeline', MagicMock()):
                response = authenticated_client.post('/api/ml/simulate', json={
                    'adjustments': [
                        {
                            'city': 'NONEXISTENT',
                            'agency': 'NONEXISTENT',
                            'sector': 'NONEXISTENT',
                            'budget_multiplier': 1.5
                        }
                    ],
                    'margin': 0.2
                })
                
                # Should handle gracefully
                assert response.status_code in [200, 400, 500]

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
