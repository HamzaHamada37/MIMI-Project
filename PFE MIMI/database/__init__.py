"""
Database Management System for MIMI Budget Elasticity Feature

This package provides comprehensive database management functionality including:
- Database schema management and migrations
- Data Access Objects (DAOs) for type-safe operations
- Backup and restore capabilities
- Flask integration
- Export and import functionality

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

# Import main components for easy access
try:
    from .budget_elasticity_db import (
        DatabaseManager,
        DatabaseService,
        BudgetScenario,
        PredictionResult,
        UserPreference,
        BudgetScenarioDAO,
        PredictionResultDAO,
        UserPreferenceDAO,
        DataExportManager,
        BackupManager,
        initialize_database_service,
        get_database_service
    )
    
    from .migrations import (
        Migration,
        MigrationManager,
        run_migrations
    )
    
    from .flask_database_integration import (
        FlaskDatabaseIntegration,
        init_database_integration,
        log_prediction_to_database,
        get_user_preference,
        set_user_preference
    )
    
    DATABASE_AVAILABLE = True
    
except ImportError as e:
    print(f"Warning: Some database components could not be imported: {e}")
    DATABASE_AVAILABLE = False

__version__ = "1.0.0"
__author__ = "MIMI Development Team"

# Package metadata
__all__ = [
    # Core classes
    'DatabaseManager',
    'DatabaseService',
    'BudgetScenario',
    'PredictionResult',
    'UserPreference',
    
    # DAO classes
    'BudgetScenarioDAO',
    'PredictionResultDAO',
    'UserPreferenceDAO',
    
    # Management classes
    'DataExportManager',
    'BackupManager',
    
    # Migration classes
    'Migration',
    'MigrationManager',
    
    # Flask integration
    'FlaskDatabaseIntegration',
    
    # Utility functions
    'initialize_database_service',
    'get_database_service',
    'run_migrations',
    'init_database_integration',
    'log_prediction_to_database',
    'get_user_preference',
    'set_user_preference',
    
    # Constants
    'DATABASE_AVAILABLE'
]
