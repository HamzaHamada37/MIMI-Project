#!/usr/bin/env python3
"""
Comprehensive Testing Framework for Budget Elasticity System

This package contains all test modules for the MIMI budget elasticity system:
- Unit tests for ML models and prediction accuracy
- Integration tests for API endpoints
- Frontend testing for user interactions
- Performance tests for load handling
- Security tests for input validation
- End-to-end user workflow testing

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import os
import sys
from pathlib import Path

# Add the parent directory to the path for imports
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

# Test configuration
TEST_CONFIG = {
    'BASE_URL': 'http://localhost:5000',
    'TEST_DATABASE': 'tests/test_budget_elasticity.db',
    'COVERAGE_THRESHOLD': 90,
    'PERFORMANCE_THRESHOLD_MS': 500,
    'LOAD_TEST_USERS': 50,
    'LOAD_TEST_DURATION': 60,
    'SECURITY_TEST_ENABLED': True,
    'BROWSER_TEST_ENABLED': True,
    'HEADLESS_BROWSER': True
}

# Test data paths
TEST_DATA_DIR = current_dir / 'data'
MOCK_DATA_DIR = current_dir / 'mocks'
FIXTURES_DIR = current_dir / 'fixtures'

# Ensure test directories exist
for directory in [TEST_DATA_DIR, MOCK_DATA_DIR, FIXTURES_DIR]:
    directory.mkdir(exist_ok=True)

__version__ = '1.0.0'
__author__ = 'MIMI Development Team'
