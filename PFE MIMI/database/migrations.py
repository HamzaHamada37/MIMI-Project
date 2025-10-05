#!/usr/bin/env python3
"""
Database Migration System for Budget Elasticity Feature

This module provides database schema migration functionality including:
- Version-based migration system
- Forward and backward migration support
- Schema validation and integrity checks
- Migration rollback capabilities

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import sqlite3
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Callable, Optional
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Migration:
    """Base migration class"""
    
    def __init__(self, version: str, description: str):
        self.version = version
        self.description = description
        self.created_at = datetime.now()
    
    def up(self, conn: sqlite3.Connection):
        """Apply migration (forward)"""
        raise NotImplementedError("Migration must implement up() method")
    
    def down(self, conn: sqlite3.Connection):
        """Rollback migration (backward)"""
        raise NotImplementedError("Migration must implement down() method")
    
    def validate(self, conn: sqlite3.Connection) -> bool:
        """Validate migration was applied correctly"""
        return True

class MigrationManager:
    """Database migration manager"""
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.migrations: Dict[str, Migration] = {}
        self._initialize_migration_table()
        self._register_migrations()
    
    @contextmanager
    def get_connection(self):
        """Get database connection"""
        conn = None
        try:
            conn = sqlite3.connect(str(self.db_path), timeout=30.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def _initialize_migration_table(self):
        """Initialize migration tracking table"""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        version TEXT PRIMARY KEY,
                        description TEXT NOT NULL,
                        applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        rollback_sql TEXT DEFAULT ''
                    )
                """)
                conn.commit()
                logger.debug("Migration table initialized")
        except Exception as e:
            logger.error(f"Failed to initialize migration table: {e}")
            raise
    
    def _register_migrations(self):
        """Register all available migrations"""
        # Migration 1.0 -> 1.1: Add performance indexes
        self.register_migration(Migration_1_0_to_1_1())
        
        # Migration 1.1 -> 1.2: Add data archival support
        self.register_migration(Migration_1_1_to_1_2())
        
        # Migration 1.2 -> 1.3: Add user activity tracking
        self.register_migration(Migration_1_2_to_1_3())
        
        logger.info(f"Registered {len(self.migrations)} migrations")
    
    def register_migration(self, migration: Migration):
        """Register a migration"""
        self.migrations[migration.version] = migration
        logger.debug(f"Registered migration: {migration.version} - {migration.description}")
    
    def get_current_version(self) -> str:
        """Get current database schema version"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT version FROM schema_migrations 
                    ORDER BY applied_at DESC 
                    LIMIT 1
                """)
                row = cursor.fetchone()
                return row['version'] if row else "1.0"
        except Exception as e:
            logger.error(f"Failed to get current version: {e}")
            return "1.0"
    
    def get_applied_migrations(self) -> List[str]:
        """Get list of applied migrations"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT version FROM schema_migrations 
                    ORDER BY applied_at ASC
                """)
                return [row['version'] for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get applied migrations: {e}")
            return []
    
    def migrate_to_version(self, target_version: str) -> bool:
        """Migrate database to specific version"""
        try:
            current_version = self.get_current_version()
            applied_migrations = set(self.get_applied_migrations())
            
            logger.info(f"Migrating from version {current_version} to {target_version}")
            
            # Determine migrations to apply
            migrations_to_apply = []
            for version, migration in sorted(self.migrations.items()):
                if version not in applied_migrations and version <= target_version:
                    migrations_to_apply.append(migration)
            
            if not migrations_to_apply:
                logger.info("No migrations to apply")
                return True
            
            # Apply migrations
            for migration in migrations_to_apply:
                if self._apply_migration(migration):
                    logger.info(f"Applied migration: {migration.version}")
                else:
                    logger.error(f"Failed to apply migration: {migration.version}")
                    return False
            
            logger.info(f"Successfully migrated to version {target_version}")
            return True
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            return False
    
    def _apply_migration(self, migration: Migration) -> bool:
        """Apply a single migration"""
        try:
            with self.get_connection() as conn:
                # Begin transaction
                conn.execute("BEGIN TRANSACTION")
                
                try:
                    # Apply migration
                    migration.up(conn)
                    
                    # Validate migration
                    if not migration.validate(conn):
                        raise Exception("Migration validation failed")
                    
                    # Record migration
                    conn.execute("""
                        INSERT INTO schema_migrations (version, description)
                        VALUES (?, ?)
                    """, (migration.version, migration.description))
                    
                    # Commit transaction
                    conn.commit()
                    return True
                    
                except Exception as e:
                    # Rollback transaction
                    conn.rollback()
                    logger.error(f"Migration {migration.version} failed: {e}")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to apply migration {migration.version}: {e}")
            return False
    
    def rollback_migration(self, version: str) -> bool:
        """Rollback a specific migration"""
        try:
            if version not in self.migrations:
                logger.error(f"Migration {version} not found")
                return False
            
            migration = self.migrations[version]
            
            with self.get_connection() as conn:
                # Begin transaction
                conn.execute("BEGIN TRANSACTION")
                
                try:
                    # Rollback migration
                    migration.down(conn)
                    
                    # Remove migration record
                    conn.execute("""
                        DELETE FROM schema_migrations WHERE version = ?
                    """, (version,))
                    
                    # Commit transaction
                    conn.commit()
                    logger.info(f"Rolled back migration: {version}")
                    return True
                    
                except Exception as e:
                    # Rollback transaction
                    conn.rollback()
                    logger.error(f"Rollback failed for migration {version}: {e}")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to rollback migration {version}: {e}")
            return False

# Specific Migration Classes

class Migration_1_0_to_1_1(Migration):
    """Migration from version 1.0 to 1.1: Add performance indexes"""
    
    def __init__(self):
        super().__init__("1.1", "Add performance indexes for query optimization")
    
    def up(self, conn: sqlite3.Connection):
        """Add performance indexes"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_predictions_processing_time ON prediction_results (processing_time_ms)",
            "CREATE INDEX IF NOT EXISTS idx_scenarios_budget_range ON budget_scenarios (budget_allocated)",
            "CREATE INDEX IF NOT EXISTS idx_scenarios_client_count ON budget_scenarios (client_count)",
            "CREATE INDEX IF NOT EXISTS idx_predictions_success_time ON prediction_results (success, created_at)"
        ]
        
        for index_sql in indexes:
            conn.execute(index_sql)
    
    def down(self, conn: sqlite3.Connection):
        """Remove performance indexes"""
        indexes = [
            "DROP INDEX IF EXISTS idx_predictions_processing_time",
            "DROP INDEX IF EXISTS idx_scenarios_budget_range",
            "DROP INDEX IF EXISTS idx_scenarios_client_count",
            "DROP INDEX IF EXISTS idx_predictions_success_time"
        ]
        
        for index_sql in indexes:
            conn.execute(index_sql)
    
    def validate(self, conn: sqlite3.Connection) -> bool:
        """Validate indexes were created"""
        cursor = conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='index' AND name LIKE 'idx_%'
        """)
        indexes = [row['name'] for row in cursor.fetchall()]
        
        required_indexes = [
            'idx_predictions_processing_time',
            'idx_scenarios_budget_range',
            'idx_scenarios_client_count',
            'idx_predictions_success_time'
        ]
        
        return all(idx in indexes for idx in required_indexes)

class Migration_1_1_to_1_2(Migration):
    """Migration from version 1.1 to 1.2: Add data archival support"""
    
    def __init__(self):
        super().__init__("1.2", "Add data archival and cleanup support")
    
    def up(self, conn: sqlite3.Connection):
        """Add archival columns"""
        # Add archival status to prediction_results
        conn.execute("""
            ALTER TABLE prediction_results 
            ADD COLUMN archived_at TIMESTAMP DEFAULT NULL
        """)
        
        # Add archival status to budget_scenarios
        conn.execute("""
            ALTER TABLE budget_scenarios 
            ADD COLUMN archived_at TIMESTAMP DEFAULT NULL
        """)
        
        # Create archival index
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_predictions_archived 
            ON prediction_results (archived_at)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_scenarios_archived 
            ON budget_scenarios (archived_at)
        """)
    
    def down(self, conn: sqlite3.Connection):
        """Remove archival columns (SQLite doesn't support DROP COLUMN easily)"""
        # Note: SQLite doesn't support DROP COLUMN directly
        # In a real scenario, you'd need to recreate the table
        logger.warning("SQLite doesn't support DROP COLUMN - archival columns will remain")
    
    def validate(self, conn: sqlite3.Connection) -> bool:
        """Validate archival columns exist"""
        # Check if columns exist
        cursor = conn.execute("PRAGMA table_info(prediction_results)")
        columns = [row['name'] for row in cursor.fetchall()]
        
        return 'archived_at' in columns

class Migration_1_2_to_1_3(Migration):
    """Migration from version 1.2 to 1.3: Add user activity tracking"""
    
    def __init__(self):
        super().__init__("1.3", "Add user activity tracking table")
    
    def up(self, conn: sqlite3.Connection):
        """Create user activity table"""
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_activity (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                user_id TEXT NOT NULL,
                activity_type TEXT NOT NULL,
                activity_data TEXT DEFAULT '{}',
                ip_address TEXT DEFAULT '',
                user_agent TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_activity_user_id 
            ON user_activity (user_id)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_activity_type 
            ON user_activity (activity_type)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_activity_created_at 
            ON user_activity (created_at)
        """)
    
    def down(self, conn: sqlite3.Connection):
        """Remove user activity table"""
        conn.execute("DROP TABLE IF EXISTS user_activity")
    
    def validate(self, conn: sqlite3.Connection) -> bool:
        """Validate user activity table exists"""
        cursor = conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='user_activity'
        """)
        return cursor.fetchone() is not None

def run_migrations(db_path: str, target_version: str = None) -> bool:
    """Run database migrations"""
    try:
        migration_manager = MigrationManager(db_path)
        
        if target_version is None:
            # Get latest version
            target_version = max(migration_manager.migrations.keys()) if migration_manager.migrations else "1.0"
        
        return migration_manager.migrate_to_version(target_version)
        
    except Exception as e:
        logger.error(f"Migration run failed: {e}")
        return False

if __name__ == "__main__":
    # Test migrations
    print("🧪 Testing Database Migration System...")
    
    test_db_path = "test_migration.db"
    
    try:
        # Run migrations
        success = run_migrations(test_db_path, "1.3")
        
        if success:
            print("✅ Migrations completed successfully")
            
            # Check current version
            manager = MigrationManager(test_db_path)
            current_version = manager.get_current_version()
            applied_migrations = manager.get_applied_migrations()
            
            print(f"📊 Current version: {current_version}")
            print(f"📊 Applied migrations: {applied_migrations}")
        else:
            print("❌ Migration failed")
            
    except Exception as e:
        print(f"❌ Migration test failed: {e}")
    
    # Cleanup test database
    try:
        Path(test_db_path).unlink(missing_ok=True)
        print("🧹 Cleaned up test database")
    except Exception as e:
        print(f"⚠️  Failed to cleanup test database: {e}")
    
    print("🎉 Migration system test completed!")
