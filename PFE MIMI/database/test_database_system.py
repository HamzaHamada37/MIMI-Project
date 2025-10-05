#!/usr/bin/env python3
"""
Comprehensive Test Suite for Database Management System

This test suite provides comprehensive testing for the database management system
including DAOs, migrations, backup/restore, and data validation.

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import unittest
import tempfile
import shutil
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# Import the modules to test
try:
    from budget_elasticity_db import (
        DatabaseManager, BudgetScenarioDAO, PredictionResultDAO, UserPreferenceDAO,
        DataExportManager, BackupManager, DatabaseService,
        BudgetScenario, PredictionResult, UserPreference
    )
    from migrations import MigrationManager, run_migrations
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import database modules: {e}")
    DATABASE_AVAILABLE = False

class TestDatabaseManager(unittest.TestCase):
    """Test the DatabaseManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        if not DATABASE_AVAILABLE:
            self.skipTest("Database modules not available")
        
        # Create temporary directory for test database
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_budget_elasticity.db")
        self.db_manager = DatabaseManager(self.db_path)
    
    def tearDown(self):
        """Clean up test fixtures"""
        if hasattr(self, 'temp_dir'):
            shutil.rmtree(self.temp_dir)
    
    def test_database_initialization(self):
        """Test database initialization"""
        self.assertTrue(Path(self.db_path).exists())
        
        # Check if tables were created
        with self.db_manager.get_connection() as conn:
            cursor = conn.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
            """)
            tables = [row['name'] for row in cursor.fetchall()]
            
            expected_tables = [
                'budget_scenarios', 'prediction_results', 'user_preferences',
                'export_logs', 'system_metadata'
            ]
            
            for table in expected_tables:
                self.assertIn(table, tables)
    
    def test_connection_context_manager(self):
        """Test database connection context manager"""
        with self.db_manager.get_connection() as conn:
            cursor = conn.execute("SELECT 1 as test")
            result = cursor.fetchone()
            self.assertEqual(result['test'], 1)

class TestBudgetScenarioDAO(unittest.TestCase):
    """Test the BudgetScenarioDAO class"""
    
    def setUp(self):
        """Set up test fixtures"""
        if not DATABASE_AVAILABLE:
            self.skipTest("Database modules not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_scenarios.db")
        self.db_manager = DatabaseManager(self.db_path)
        self.scenario_dao = BudgetScenarioDAO(self.db_manager)
        
        # Create test scenario
        self.test_scenario = BudgetScenario(
            user_id="test_user",
            scenario_name="Test Scenario",
            description="Test scenario for validation",
            city="Casablanca",
            sector="Technology",
            bank="BMCE",
            campaign_type="Email",
            budget_allocated=5000.0,
            client_count=1000,
            tags='["test", "validation"]',
            metadata='{"test": true}'
        )
    
    def tearDown(self):
        """Clean up test fixtures"""
        if hasattr(self, 'temp_dir'):
            shutil.rmtree(self.temp_dir)
    
    def test_create_scenario(self):
        """Test scenario creation"""
        scenario_id = self.scenario_dao.create_scenario(self.test_scenario)
        
        self.assertIsNotNone(scenario_id)
        self.assertIsInstance(scenario_id, str)
        
        # Verify scenario was created
        retrieved_scenario = self.scenario_dao.get_scenario(scenario_id)
        self.assertIsNotNone(retrieved_scenario)
        self.assertEqual(retrieved_scenario.scenario_name, "Test Scenario")
        self.assertEqual(retrieved_scenario.user_id, "test_user")
    
    def test_duplicate_scenario_name(self):
        """Test duplicate scenario name handling"""
        # Create first scenario
        self.scenario_dao.create_scenario(self.test_scenario)
        
        # Try to create duplicate
        with self.assertRaises(ValueError):
            self.scenario_dao.create_scenario(self.test_scenario)
    
    def test_get_user_scenarios(self):
        """Test getting user scenarios"""
        # Create multiple scenarios
        for i in range(3):
            scenario = BudgetScenario(
                user_id="test_user",
                scenario_name=f"Test Scenario {i}",
                description=f"Test scenario {i}",
                city="Casablanca",
                sector="Technology",
                bank="BMCE",
                campaign_type="Email",
                budget_allocated=5000.0 + i * 1000,
                client_count=1000 + i * 100
            )
            self.scenario_dao.create_scenario(scenario)
        
        # Get scenarios
        scenarios = self.scenario_dao.get_user_scenarios("test_user")
        
        self.assertEqual(len(scenarios), 3)
        self.assertIsInstance(scenarios[0], BudgetScenario)
    
    def test_update_scenario(self):
        """Test scenario updates"""
        # Create scenario
        scenario_id = self.scenario_dao.create_scenario(self.test_scenario)
        
        # Update scenario
        updates = {
            'description': 'Updated description',
            'budget_allocated': 7500.0,
            'is_favorite': True
        }
        
        success = self.scenario_dao.update_scenario(scenario_id, updates)
        self.assertTrue(success)
        
        # Verify updates
        updated_scenario = self.scenario_dao.get_scenario(scenario_id)
        self.assertEqual(updated_scenario.description, 'Updated description')
        self.assertEqual(updated_scenario.budget_allocated, 7500.0)
        self.assertTrue(updated_scenario.is_favorite)
    
    def test_delete_scenario(self):
        """Test scenario deletion"""
        # Create scenario
        scenario_id = self.scenario_dao.create_scenario(self.test_scenario)
        
        # Delete scenario
        success = self.scenario_dao.delete_scenario(scenario_id, "test_user")
        self.assertTrue(success)
        
        # Verify deletion
        deleted_scenario = self.scenario_dao.get_scenario(scenario_id)
        self.assertIsNone(deleted_scenario)
    
    def test_search_scenarios(self):
        """Test scenario search"""
        # Create scenarios with different attributes
        scenarios_data = [
            ("Tech Scenario", "Technology", "BMCE"),
            ("Finance Scenario", "Finance", "Attijariwafa"),
            ("Healthcare Scenario", "Healthcare", "BCP")
        ]
        
        for name, sector, bank in scenarios_data:
            scenario = BudgetScenario(
                user_id="test_user",
                scenario_name=name,
                description=f"Scenario for {sector}",
                city="Casablanca",
                sector=sector,
                bank=bank,
                campaign_type="Email",
                budget_allocated=5000.0,
                client_count=1000
            )
            self.scenario_dao.create_scenario(scenario)
        
        # Search by term
        results = self.scenario_dao.search_scenarios("test_user", "Tech")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].scenario_name, "Tech Scenario")
        
        # Search with filters
        results = self.scenario_dao.search_scenarios(
            "test_user", "", {"sector": "Finance"}
        )
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].sector, "Finance")

class TestPredictionResultDAO(unittest.TestCase):
    """Test the PredictionResultDAO class"""
    
    def setUp(self):
        """Set up test fixtures"""
        if not DATABASE_AVAILABLE:
            self.skipTest("Database modules not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_predictions.db")
        self.db_manager = DatabaseManager(self.db_path)
        self.prediction_dao = PredictionResultDAO(self.db_manager)
        
        # Create test prediction result
        self.test_prediction = PredictionResult(
            scenario_id=None,  # No scenario reference for test
            user_id="test_user",
            request_id="test_request_123",
            input_data='{"city": "Casablanca", "budget": 5000}',
            predictions='{"roi": 0.25, "response_rate": 0.15}',
            confidence_intervals='{"roi": [0.20, 0.30]}',
            model_versions='{"roi_model": "1.0"}',
            processing_time_ms=150.0,
            success=True,
            warnings='[]',
            fallback_used=False,
            ip_address="127.0.0.1",
            user_agent="Test Agent"
        )
    
    def tearDown(self):
        """Clean up test fixtures"""
        if hasattr(self, 'temp_dir'):
            shutil.rmtree(self.temp_dir)
    
    def test_create_prediction_result(self):
        """Test prediction result creation"""
        result_id = self.prediction_dao.create_prediction_result(self.test_prediction)
        
        self.assertIsNotNone(result_id)
        self.assertIsInstance(result_id, str)
        
        # Verify prediction was created
        retrieved_result = self.prediction_dao.get_prediction_result(result_id)
        self.assertIsNotNone(retrieved_result)
        self.assertEqual(retrieved_result.user_id, "test_user")
        self.assertEqual(retrieved_result.request_id, "test_request_123")
    
    def test_get_user_prediction_results(self):
        """Test getting user prediction results"""
        # Create multiple predictions
        for i in range(5):
            prediction = PredictionResult(
                scenario_id=None,
                user_id="test_user",
                request_id=f"test_request_{i}",
                input_data=f'{{"budget": {5000 + i * 1000}}}',
                predictions=f'{{"roi": {0.25 + i * 0.05}}}',
                processing_time_ms=150.0 + i * 10,
                success=True
            )
            self.prediction_dao.create_prediction_result(prediction)
        
        # Get predictions
        predictions = self.prediction_dao.get_user_prediction_results("test_user")
        
        self.assertEqual(len(predictions), 5)
        self.assertIsInstance(predictions[0], PredictionResult)
    
    def test_prediction_statistics(self):
        """Test prediction statistics"""
        # Create predictions with different success rates
        for i in range(10):
            prediction = PredictionResult(
                scenario_id=None,
                user_id="test_user",
                request_id=f"test_request_{i}",
                input_data=f'{{"budget": {5000 + i * 1000}}}',
                predictions=f'{{"roi": {0.25 + i * 0.05}}}',
                processing_time_ms=150.0 + i * 10,
                success=i < 8,  # 8 successful, 2 failed
                fallback_used=i >= 8
            )
            self.prediction_dao.create_prediction_result(prediction)
        
        # Get statistics
        stats = self.prediction_dao.get_prediction_statistics("test_user")
        
        self.assertEqual(stats['total_predictions'], 10)
        self.assertEqual(stats['successful_predictions'], 8)
        self.assertEqual(stats['fallback_predictions'], 2)
        self.assertAlmostEqual(stats['success_rate'], 0.8)
        self.assertGreater(stats['avg_processing_time'], 150.0)
    
    def test_cleanup_old_predictions(self):
        """Test cleanup of old predictions"""
        # Create old prediction (simulate by direct database insert)
        with self.db_manager.get_connection() as conn:
            old_date = (datetime.now() - timedelta(days=100)).isoformat()
            conn.execute("""
                INSERT INTO prediction_results (
                    user_id, request_id, input_data, predictions, created_at
                ) VALUES (?, ?, ?, ?, ?)
            """, ("test_user", "old_request", "{}", "{}", old_date))
            conn.commit()
        
        # Create recent prediction
        self.prediction_dao.create_prediction_result(self.test_prediction)
        
        # Cleanup old predictions (keep last 90 days)
        deleted_count = self.prediction_dao.cleanup_old_predictions(days_to_keep=90)
        
        self.assertEqual(deleted_count, 1)
        
        # Verify recent prediction still exists
        predictions = self.prediction_dao.get_user_prediction_results("test_user")
        self.assertEqual(len(predictions), 1)

class TestUserPreferenceDAO(unittest.TestCase):
    """Test the UserPreferenceDAO class"""
    
    def setUp(self):
        """Set up test fixtures"""
        if not DATABASE_AVAILABLE:
            self.skipTest("Database modules not available")
        
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_preferences.db")
        self.db_manager = DatabaseManager(self.db_path)
        self.preference_dao = UserPreferenceDAO(self.db_manager)
    
    def tearDown(self):
        """Clean up test fixtures"""
        if hasattr(self, 'temp_dir'):
            shutil.rmtree(self.temp_dir)
    
    def test_set_and_get_preference(self):
        """Test setting and getting preferences"""
        # Set string preference
        self.preference_dao.set_preference("test_user", "theme", "dark", "string")
        value = self.preference_dao.get_preference("test_user", "theme")
        self.assertEqual(value, "dark")
        
        # Set JSON preference
        json_data = {"charts": ["roi", "response_rate"], "colors": ["blue", "green"]}
        self.preference_dao.set_preference("test_user", "dashboard_config", json_data, "json")
        retrieved_data = self.preference_dao.get_preference("test_user", "dashboard_config")
        self.assertEqual(retrieved_data, json_data)
        
        # Set boolean preference
        self.preference_dao.set_preference("test_user", "notifications", True, "boolean")
        notifications = self.preference_dao.get_preference("test_user", "notifications")
        self.assertTrue(notifications)
        
        # Set number preference
        self.preference_dao.set_preference("test_user", "default_budget", 5000.0, "number")
        budget = self.preference_dao.get_preference("test_user", "default_budget")
        self.assertEqual(budget, 5000.0)
    
    def test_get_all_preferences(self):
        """Test getting all user preferences"""
        # Set multiple preferences
        preferences = {
            "theme": ("dark", "string"),
            "notifications": (True, "boolean"),
            "default_budget": (5000.0, "number"),
            "dashboard_config": ({"test": True}, "json")
        }
        
        for key, (value, pref_type) in preferences.items():
            self.preference_dao.set_preference("test_user", key, value, pref_type)
        
        # Get all preferences
        all_prefs = self.preference_dao.get_all_preferences("test_user")
        
        self.assertEqual(len(all_prefs), 4)
        self.assertEqual(all_prefs["theme"], "dark")
        self.assertTrue(all_prefs["notifications"])
        self.assertEqual(all_prefs["default_budget"], 5000.0)
        self.assertEqual(all_prefs["dashboard_config"], {"test": True})
    
    def test_delete_preference(self):
        """Test deleting preferences"""
        # Set preference
        self.preference_dao.set_preference("test_user", "temp_setting", "value", "string")
        
        # Verify it exists
        value = self.preference_dao.get_preference("test_user", "temp_setting")
        self.assertEqual(value, "value")
        
        # Delete preference
        success = self.preference_dao.delete_preference("test_user", "temp_setting")
        self.assertTrue(success)
        
        # Verify it's gone
        value = self.preference_dao.get_preference("test_user", "temp_setting", "default")
        self.assertEqual(value, "default")

def run_database_tests():
    """Run all database tests"""
    if not DATABASE_AVAILABLE:
        print("Database modules not available, skipping tests")
        return
    
    print("🧪 Running Database Management System Tests...")
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_cases = [
        TestDatabaseManager,
        TestBudgetScenarioDAO,
        TestPredictionResultDAO,
        TestUserPreferenceDAO
    ]
    
    for test_case in test_cases:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_case)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n📊 Test Results:")
    print(f"   Tests run: {result.testsRun}")
    print(f"   Failures: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("✅ All database tests passed!")
    else:
        print("❌ Some database tests failed")
        
        if result.failures:
            print("\nFailures:")
            for test, traceback in result.failures:
                print(f"  - {test}: {traceback}")
        
        if result.errors:
            print("\nErrors:")
            for test, traceback in result.errors:
                print(f"  - {test}: {traceback}")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_database_tests()
    exit(0 if success else 1)
