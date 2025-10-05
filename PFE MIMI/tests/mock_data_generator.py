#!/usr/bin/env python3
"""
Mock Data Generator for Budget Elasticity Testing

This module generates realistic mock data for testing:
- Prediction input data
- Expected prediction results
- Database test records
- Performance test datasets
- Security test payloads

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import random
import numpy as np
import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path
import uuid

class MockDataConfig:
    """Configuration for mock data generation"""
    
    # Realistic data ranges
    CITIES = ['Casablanca', 'Rabat', 'Marrakech', 'Fes', 'Tangier', 'Agadir', 'Meknes', 'Oujda', 'Kenitra', 'Tetouan']
    SECTORS = ['Technology', 'Finance', 'Healthcare', 'Retail', 'Education', 'Manufacturing', 'Tourism', 'Agriculture', 'Energy', 'Telecommunications']
    BANKS = ['BMCE', 'Attijariwafa', 'BCP', 'CIH', 'CDM', 'Credit du Maroc', 'SGMB', 'Bank Al-Maghrib', 'BMCI', 'CFG Bank']
    CAMPAIGN_TYPES = ['Email', 'SMS', 'Social Media', 'Direct Mail', 'Phone', 'Online Display', 'Radio', 'TV', 'Print', 'Outdoor']
    
    # Budget ranges (in MAD)
    MIN_BUDGET = 1000
    MAX_BUDGET = 100000
    
    # Client count ranges
    MIN_CLIENTS = 100
    MAX_CLIENTS = 10000
    
    # Response rate ranges (realistic for marketing campaigns)
    MIN_RESPONSE_RATE = 0.005  # 0.5%
    MAX_RESPONSE_RATE = 0.15   # 15%
    
    # ROI ranges (realistic for marketing)
    MIN_ROI = -50  # -50% (loss)
    MAX_ROI = 300  # 300% (excellent return)

class PredictionDataGenerator:
    """Generate mock prediction input data"""
    
    @staticmethod
    def generate_single_prediction(seed=None):
        """Generate a single prediction input"""
        if seed:
            random.seed(seed)
            np.random.seed(seed)
        
        return {
            'city': random.choice(MockDataConfig.CITIES),
            'sector': random.choice(MockDataConfig.SECTORS),
            'bank': random.choice(MockDataConfig.BANKS),
            'campaign_type': random.choice(MockDataConfig.CAMPAIGN_TYPES),
            'budget_allocated': round(random.uniform(MockDataConfig.MIN_BUDGET, MockDataConfig.MAX_BUDGET), 2),
            'client_count': random.randint(MockDataConfig.MIN_CLIENTS, MockDataConfig.MAX_CLIENTS)
        }
    
    @staticmethod
    def generate_batch_predictions(count=100, seed=None):
        """Generate multiple prediction inputs"""
        if seed:
            random.seed(seed)
            np.random.seed(seed)
        
        predictions = []
        for i in range(count):
            predictions.append(PredictionDataGenerator.generate_single_prediction())
        
        return predictions
    
    @staticmethod
    def generate_edge_cases():
        """Generate edge case prediction inputs for testing"""
        edge_cases = []
        
        # Minimum values
        edge_cases.append({
            'city': MockDataConfig.CITIES[0],
            'sector': MockDataConfig.SECTORS[0],
            'bank': MockDataConfig.BANKS[0],
            'campaign_type': MockDataConfig.CAMPAIGN_TYPES[0],
            'budget_allocated': MockDataConfig.MIN_BUDGET,
            'client_count': MockDataConfig.MIN_CLIENTS
        })
        
        # Maximum values
        edge_cases.append({
            'city': MockDataConfig.CITIES[-1],
            'sector': MockDataConfig.SECTORS[-1],
            'bank': MockDataConfig.BANKS[-1],
            'campaign_type': MockDataConfig.CAMPAIGN_TYPES[-1],
            'budget_allocated': MockDataConfig.MAX_BUDGET,
            'client_count': MockDataConfig.MAX_CLIENTS
        })
        
        # Unusual combinations
        edge_cases.append({
            'city': 'Casablanca',
            'sector': 'Agriculture',  # Unusual for Casablanca
            'bank': 'BMCE',
            'campaign_type': 'TV',    # Expensive for agriculture
            'budget_allocated': 50000,
            'client_count': 500       # Low client count for high budget
        })
        
        return edge_cases

class PredictionResultGenerator:
    """Generate realistic prediction results"""
    
    @staticmethod
    def generate_realistic_result(input_data, seed=None):
        """Generate realistic prediction result based on input"""
        if seed:
            random.seed(seed)
            np.random.seed(seed)
        
        # Base calculations with some realistic logic
        budget = input_data['budget_allocated']
        clients = input_data['client_count']
        
        # Sector influence on response rate
        sector_multipliers = {
            'Technology': 1.2,
            'Finance': 1.1,
            'Healthcare': 1.0,
            'Retail': 0.9,
            'Education': 0.8
        }
        
        # Campaign type influence
        campaign_multipliers = {
            'Email': 1.0,
            'SMS': 1.1,
            'Social Media': 0.9,
            'Direct Mail': 0.8,
            'Phone': 1.3
        }
        
        # Calculate base response rate
        base_response_rate = random.uniform(MockDataConfig.MIN_RESPONSE_RATE, MockDataConfig.MAX_RESPONSE_RATE)
        
        # Apply multipliers
        sector_mult = sector_multipliers.get(input_data['sector'], 1.0)
        campaign_mult = campaign_multipliers.get(input_data['campaign_type'], 1.0)
        
        predicted_response_rate = min(0.2, base_response_rate * sector_mult * campaign_mult)
        
        # Calculate revenue (response rate * clients * average value per client)
        avg_value_per_client = budget / clients * random.uniform(1.5, 4.0)  # Realistic multiplier
        predicted_revenue = predicted_response_rate * clients * avg_value_per_client
        
        # Calculate ROI
        predicted_roi = ((predicted_revenue - budget) / budget) * 100
        
        # Add some randomness
        predicted_response_rate *= random.uniform(0.8, 1.2)
        predicted_revenue *= random.uniform(0.8, 1.2)
        predicted_roi *= random.uniform(0.8, 1.2)
        
        # Ensure realistic bounds
        predicted_response_rate = max(0.001, min(0.2, predicted_response_rate))
        predicted_revenue = max(0, predicted_revenue)
        predicted_roi = max(-90, min(500, predicted_roi))
        
        return {
            'predicted_response_rate': round(predicted_response_rate, 4),
            'predicted_revenue': round(predicted_revenue, 2),
            'predicted_roi': round(predicted_roi, 2),
            'confidence_score': round(random.uniform(0.7, 0.95), 3)
        }

class DatabaseTestDataGenerator:
    """Generate test data for database operations"""
    
    @staticmethod
    def generate_budget_scenario(scenario_id=None):
        """Generate a budget scenario record"""
        if not scenario_id:
            scenario_id = str(uuid.uuid4())
        
        prediction_data = PredictionDataGenerator.generate_single_prediction()
        
        return {
            'id': scenario_id,
            'name': f"Test Scenario {random.randint(1, 1000)}",
            'description': f"Generated test scenario for {prediction_data['sector']} in {prediction_data['city']}",
            'parameters': json.dumps(prediction_data),
            'created_by': f"test_user_{random.randint(1, 100)}",
            'created_at': datetime.now().isoformat(),
            'is_favorite': random.choice([True, False]),
            'tags': json.dumps(random.sample(['test', 'demo', 'analysis', 'campaign', 'budget'], k=random.randint(1, 3)))
        }
    
    @staticmethod
    def generate_prediction_result(scenario_id=None, prediction_id=None):
        """Generate a prediction result record"""
        if not prediction_id:
            prediction_id = str(uuid.uuid4())
        
        if not scenario_id:
            scenario_id = str(uuid.uuid4())
        
        input_data = PredictionDataGenerator.generate_single_prediction()
        result_data = PredictionResultGenerator.generate_realistic_result(input_data)
        
        return {
            'id': prediction_id,
            'scenario_id': scenario_id,
            'input_parameters': json.dumps(input_data),
            'prediction_results': json.dumps(result_data),
            'model_version': f"v{random.randint(1, 5)}.{random.randint(0, 9)}",
            'execution_time_ms': random.randint(50, 500),
            'created_at': datetime.now().isoformat(),
            'confidence_score': result_data['confidence_score']
        }
    
    @staticmethod
    def generate_user_preference(user_id=None):
        """Generate a user preference record"""
        if not user_id:
            user_id = f"test_user_{random.randint(1, 100)}"
        
        preferences = {
            'default_city': random.choice(MockDataConfig.CITIES),
            'default_sector': random.choice(MockDataConfig.SECTORS),
            'preferred_chart_type': random.choice(['line', 'bar', 'pie', 'scatter']),
            'auto_save': random.choice([True, False]),
            'email_notifications': random.choice([True, False]),
            'theme': random.choice(['light', 'dark', 'auto'])
        }
        
        return {
            'user_id': user_id,
            'preference_key': random.choice(['dashboard_layout', 'chart_preferences', 'notification_settings']),
            'preference_value': json.dumps(preferences),
            'preference_type': 'json',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }

class PerformanceTestDataGenerator:
    """Generate data for performance testing"""
    
    @staticmethod
    def generate_load_test_dataset(size=1000):
        """Generate dataset for load testing"""
        dataset = []
        
        for i in range(size):
            # Create varied data to avoid caching effects
            data = PredictionDataGenerator.generate_single_prediction(seed=i)
            
            # Add some variation to ensure different cache keys
            data['budget_allocated'] += random.uniform(-100, 100)
            data['client_count'] += random.randint(-50, 50)
            
            # Ensure valid ranges
            data['budget_allocated'] = max(MockDataConfig.MIN_BUDGET, data['budget_allocated'])
            data['client_count'] = max(MockDataConfig.MIN_CLIENTS, data['client_count'])
            
            dataset.append(data)
        
        return dataset
    
    @staticmethod
    def generate_stress_test_scenarios():
        """Generate scenarios for stress testing"""
        scenarios = []
        
        # High-frequency scenarios
        for i in range(100):
            scenarios.append({
                'name': f'high_freq_scenario_{i}',
                'data': PredictionDataGenerator.generate_single_prediction(),
                'frequency': random.randint(10, 50)  # requests per minute
            })
        
        # Resource-intensive scenarios
        for i in range(20):
            data = PredictionDataGenerator.generate_single_prediction()
            data['client_count'] = random.randint(5000, 10000)  # Large client counts
            data['budget_allocated'] = random.uniform(50000, 100000)  # Large budgets
            
            scenarios.append({
                'name': f'resource_intensive_scenario_{i}',
                'data': data,
                'frequency': random.randint(1, 5)  # Lower frequency but more intensive
            })
        
        return scenarios

class SecurityTestDataGenerator:
    """Generate data for security testing"""
    
    @staticmethod
    def generate_malicious_payloads():
        """Generate various malicious payloads for security testing"""
        payloads = {
            'sql_injection': [
                "'; DROP TABLE users; --",
                "' OR '1'='1",
                "'; SELECT * FROM budget_scenarios; --",
                "' UNION SELECT * FROM sqlite_master --",
                "admin'--",
                "' OR 1=1 --"
            ],
            'xss': [
                "<script>alert('xss')</script>",
                "javascript:alert('xss')",
                "<img src=x onerror=alert('xss')>",
                "<svg onload=alert('xss')>",
                "';alert('xss');//"
            ],
            'command_injection': [
                "; ls -la",
                "| dir",
                "&& whoami",
                "; cat /etc/passwd",
                "| type C:\\Windows\\System32\\drivers\\etc\\hosts"
            ],
            'path_traversal': [
                "../../../etc/passwd",
                "..\\..\\..\\windows\\system32\\drivers\\etc\\hosts",
                "....//....//....//etc/passwd",
                "%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd"
            ]
        }
        
        return payloads
    
    @staticmethod
    def generate_invalid_inputs():
        """Generate invalid inputs for validation testing"""
        invalid_inputs = []
        
        # Invalid data types
        base_data = PredictionDataGenerator.generate_single_prediction()
        
        # String where number expected
        invalid_data = base_data.copy()
        invalid_data['budget_allocated'] = "not_a_number"
        invalid_inputs.append(invalid_data)
        
        # Negative values where positive expected
        invalid_data = base_data.copy()
        invalid_data['client_count'] = -100
        invalid_inputs.append(invalid_data)
        
        # Extremely large values
        invalid_data = base_data.copy()
        invalid_data['budget_allocated'] = 999999999999999
        invalid_inputs.append(invalid_data)
        
        # Empty strings
        invalid_data = base_data.copy()
        invalid_data['city'] = ""
        invalid_inputs.append(invalid_data)
        
        # None values
        invalid_data = base_data.copy()
        invalid_data['sector'] = None
        invalid_inputs.append(invalid_data)
        
        return invalid_inputs

def save_test_datasets():
    """Save generated test datasets to files"""
    test_data_dir = Path(__file__).parent / 'data'
    test_data_dir.mkdir(exist_ok=True)
    
    # Generate and save various datasets
    datasets = {
        'prediction_inputs.json': PredictionDataGenerator.generate_batch_predictions(100),
        'edge_cases.json': PredictionDataGenerator.generate_edge_cases(),
        'load_test_data.json': PerformanceTestDataGenerator.generate_load_test_dataset(500),
        'stress_test_scenarios.json': PerformanceTestDataGenerator.generate_stress_test_scenarios(),
        'security_payloads.json': SecurityTestDataGenerator.generate_malicious_payloads(),
        'invalid_inputs.json': SecurityTestDataGenerator.generate_invalid_inputs()
    }
    
    for filename, data in datasets.items():
        filepath = test_data_dir / filename
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        print(f"✅ Saved {filename} with {len(data) if isinstance(data, list) else 'multiple'} records")
    
    print(f"📁 Test datasets saved to: {test_data_dir}")

if __name__ == '__main__':
    print("🎲 Generating mock test datasets...")
    save_test_datasets()
    print("✅ Mock data generation completed!")
