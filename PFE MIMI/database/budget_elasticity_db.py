#!/usr/bin/env python3
"""
Comprehensive Data Management System for Budget Elasticity Feature

This module provides complete database management including:
- Database schema for storing analysis results
- User preference storage (saved scenarios, favorite segments)
- Historical prediction logging for model improvement
- Data export and import functionality
- Data cleanup and archival processes

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import sqlite3
import json
import logging
import hashlib
import shutil
import gzip
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from contextlib import contextmanager
import threading
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class BudgetScenario:
    """Budget scenario data structure"""
    id: Optional[str] = None
    user_id: str = ""
    scenario_name: str = ""
    description: str = ""
    city: str = ""
    sector: str = ""
    bank: str = ""
    campaign_type: str = ""
    budget_allocated: float = 0.0
    client_count: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_favorite: bool = False
    tags: str = ""  # JSON string of tags
    metadata: str = "{}"  # JSON string for additional data

@dataclass
class PredictionResult:
    """Prediction result data structure"""
    id: Optional[str] = None
    scenario_id: str = ""
    user_id: str = ""
    request_id: str = ""
    input_data: str = "{}"  # JSON string
    predictions: str = "{}"  # JSON string
    confidence_intervals: str = "{}"  # JSON string
    model_versions: str = "{}"  # JSON string
    processing_time_ms: float = 0.0
    success: bool = True
    warnings: str = "[]"  # JSON string
    fallback_used: bool = False
    created_at: Optional[datetime] = None
    ip_address: str = ""
    user_agent: str = ""

@dataclass
class UserPreference:
    """User preference data structure"""
    id: Optional[str] = None
    user_id: str = ""
    preference_key: str = ""
    preference_value: str = ""
    preference_type: str = "string"  # string, json, boolean, number
    description: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class DatabaseManager:
    """
    Comprehensive database manager for budget elasticity data
    """
    
    def __init__(self, db_path: str = "database/budget_elasticity.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        
        # Database configuration
        self.connection_timeout = 30.0
        self.max_connections = 10
        self.backup_retention_days = 30
        
        # Initialize database
        self._initialize_database()
        
        logger.info(f"DatabaseManager initialized with database: {self.db_path}")
    
    def _initialize_database(self):
        """Initialize database with schema creation"""
        try:
            with self.get_connection() as conn:
                self._create_tables(conn)
                self._create_indexes(conn)
                self._create_triggers(conn)
                logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get database connection with proper error handling"""
        conn = None
        try:
            conn = sqlite3.connect(
                str(self.db_path),
                timeout=self.connection_timeout,
                check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA synchronous = NORMAL")
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def _create_tables(self, conn: sqlite3.Connection):
        """Create database tables with comprehensive schema"""
        
        # Budget scenarios table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS budget_scenarios (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                user_id TEXT NOT NULL,
                scenario_name TEXT NOT NULL,
                description TEXT DEFAULT '',
                city TEXT NOT NULL,
                sector TEXT NOT NULL,
                bank TEXT NOT NULL,
                campaign_type TEXT NOT NULL,
                budget_allocated REAL NOT NULL CHECK (budget_allocated > 0),
                client_count INTEGER NOT NULL CHECK (client_count > 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_favorite BOOLEAN DEFAULT FALSE,
                tags TEXT DEFAULT '[]',
                metadata TEXT DEFAULT '{}',
                UNIQUE(user_id, scenario_name)
            )
        """)
        
        # Prediction results table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prediction_results (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                scenario_id TEXT DEFAULT NULL,
                user_id TEXT NOT NULL,
                request_id TEXT NOT NULL,
                input_data TEXT NOT NULL,
                predictions TEXT NOT NULL,
                confidence_intervals TEXT DEFAULT '{}',
                model_versions TEXT DEFAULT '{}',
                processing_time_ms REAL DEFAULT 0.0,
                success BOOLEAN DEFAULT TRUE,
                warnings TEXT DEFAULT '[]',
                fallback_used BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT DEFAULT '',
                user_agent TEXT DEFAULT ''
            )
        """)
        
        # User preferences table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                user_id TEXT NOT NULL,
                preference_key TEXT NOT NULL,
                preference_value TEXT NOT NULL,
                preference_type TEXT DEFAULT 'string' CHECK (preference_type IN ('string', 'json', 'boolean', 'number')),
                description TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, preference_key)
            )
        """)
        
        # Data export logs table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS export_logs (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                user_id TEXT NOT NULL,
                export_type TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_size INTEGER DEFAULT 0,
                record_count INTEGER DEFAULT 0,
                export_format TEXT NOT NULL,
                filters TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed')),
                error_message TEXT DEFAULT ''
            )
        """)
        
        # System metadata table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS system_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                description TEXT DEFAULT '',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Insert initial system metadata
        conn.execute("""
            INSERT OR IGNORE INTO system_metadata (key, value, description)
            VALUES 
                ('schema_version', '1.0', 'Database schema version'),
                ('created_at', ?, 'Database creation timestamp'),
                ('last_backup', '', 'Last backup timestamp'),
                ('total_predictions', '0', 'Total number of predictions made')
        """, (datetime.now().isoformat(),))
        
        conn.commit()
        logger.info("Database tables created successfully")
    
    def _create_indexes(self, conn: sqlite3.Connection):
        """Create database indexes for query performance"""
        
        indexes = [
            # Budget scenarios indexes
            "CREATE INDEX IF NOT EXISTS idx_scenarios_user_id ON budget_scenarios (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_scenarios_created_at ON budget_scenarios (created_at)",
            "CREATE INDEX IF NOT EXISTS idx_scenarios_city_sector ON budget_scenarios (city, sector)",
            "CREATE INDEX IF NOT EXISTS idx_scenarios_is_favorite ON budget_scenarios (is_favorite)",
            
            # Prediction results indexes
            "CREATE INDEX IF NOT EXISTS idx_predictions_user_id ON prediction_results (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_predictions_scenario_id ON prediction_results (scenario_id)",
            "CREATE INDEX IF NOT EXISTS idx_predictions_created_at ON prediction_results (created_at)",
            "CREATE INDEX IF NOT EXISTS idx_predictions_success ON prediction_results (success)",
            "CREATE INDEX IF NOT EXISTS idx_predictions_request_id ON prediction_results (request_id)",
            
            # User preferences indexes
            "CREATE INDEX IF NOT EXISTS idx_preferences_user_id ON user_preferences (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_preferences_key ON user_preferences (preference_key)",
            
            # Export logs indexes
            "CREATE INDEX IF NOT EXISTS idx_exports_user_id ON export_logs (user_id)",
            "CREATE INDEX IF NOT EXISTS idx_exports_created_at ON export_logs (created_at)",
            "CREATE INDEX IF NOT EXISTS idx_exports_status ON export_logs (status)"
        ]
        
        for index_sql in indexes:
            conn.execute(index_sql)
        
        conn.commit()
        logger.info("Database indexes created successfully")
    
    def _create_triggers(self, conn: sqlite3.Connection):
        """Create database triggers for data integrity"""
        
        # Update timestamp trigger for budget_scenarios
        conn.execute("""
            CREATE TRIGGER IF NOT EXISTS update_scenarios_timestamp
            AFTER UPDATE ON budget_scenarios
            FOR EACH ROW
            BEGIN
                UPDATE budget_scenarios 
                SET updated_at = CURRENT_TIMESTAMP 
                WHERE id = NEW.id;
            END
        """)
        
        # Update timestamp trigger for user_preferences
        conn.execute("""
            CREATE TRIGGER IF NOT EXISTS update_preferences_timestamp
            AFTER UPDATE ON user_preferences
            FOR EACH ROW
            BEGIN
                UPDATE user_preferences 
                SET updated_at = CURRENT_TIMESTAMP 
                WHERE id = NEW.id;
            END
        """)
        
        # Update total predictions counter
        conn.execute("""
            CREATE TRIGGER IF NOT EXISTS update_prediction_counter
            AFTER INSERT ON prediction_results
            FOR EACH ROW
            BEGIN
                UPDATE system_metadata 
                SET value = CAST((CAST(value AS INTEGER) + 1) AS TEXT),
                    updated_at = CURRENT_TIMESTAMP
                WHERE key = 'total_predictions';
            END
        """)
        
        conn.commit()
        logger.info("Database triggers created successfully")

class BudgetScenarioDAO:
    """Data Access Object for budget scenarios"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def create_scenario(self, scenario: BudgetScenario) -> str:
        """Create a new budget scenario"""
        try:
            with self.db_manager.get_connection() as conn:
                scenario_id = str(uuid.uuid4())

                conn.execute("""
                    INSERT INTO budget_scenarios (
                        id, user_id, scenario_name, description, city, sector, bank,
                        campaign_type, budget_allocated, client_count, is_favorite, tags, metadata
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    scenario_id, scenario.user_id, scenario.scenario_name, scenario.description,
                    scenario.city, scenario.sector, scenario.bank, scenario.campaign_type,
                    scenario.budget_allocated, scenario.client_count, scenario.is_favorite,
                    scenario.tags, scenario.metadata
                ))

                conn.commit()
                logger.info(f"Created budget scenario: {scenario_id}")
                return scenario_id

        except sqlite3.IntegrityError as e:
            logger.error(f"Scenario creation failed - integrity error: {e}")
            raise ValueError(f"Scenario with name '{scenario.scenario_name}' already exists for user")
        except Exception as e:
            logger.error(f"Failed to create scenario: {e}")
            raise

    def get_scenario(self, scenario_id: str) -> Optional[BudgetScenario]:
        """Get a budget scenario by ID"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT * FROM budget_scenarios WHERE id = ?
                """, (scenario_id,))

                row = cursor.fetchone()
                if row:
                    return self._row_to_scenario(row)
                return None

        except Exception as e:
            logger.error(f"Failed to get scenario {scenario_id}: {e}")
            raise

    def get_user_scenarios(self, user_id: str, limit: int = 100, offset: int = 0,
                          favorites_only: bool = False) -> List[BudgetScenario]:
        """Get scenarios for a specific user"""
        try:
            with self.db_manager.get_connection() as conn:
                query = """
                    SELECT * FROM budget_scenarios
                    WHERE user_id = ?
                """
                params = [user_id]

                if favorites_only:
                    query += " AND is_favorite = TRUE"

                query += " ORDER BY updated_at DESC LIMIT ? OFFSET ?"
                params.extend([limit, offset])

                cursor = conn.execute(query, params)
                rows = cursor.fetchall()

                return [self._row_to_scenario(row) for row in rows]

        except Exception as e:
            logger.error(f"Failed to get user scenarios for {user_id}: {e}")
            raise

    def update_scenario(self, scenario_id: str, updates: Dict[str, Any]) -> bool:
        """Update a budget scenario"""
        try:
            if not updates:
                return True

            # Build dynamic update query
            set_clauses = []
            params = []

            allowed_fields = {
                'scenario_name', 'description', 'city', 'sector', 'bank',
                'campaign_type', 'budget_allocated', 'client_count',
                'is_favorite', 'tags', 'metadata'
            }

            for field, value in updates.items():
                if field in allowed_fields:
                    set_clauses.append(f"{field} = ?")
                    params.append(value)

            if not set_clauses:
                return True

            params.append(scenario_id)

            with self.db_manager.get_connection() as conn:
                query = f"""
                    UPDATE budget_scenarios
                    SET {', '.join(set_clauses)}
                    WHERE id = ?
                """

                cursor = conn.execute(query, params)
                conn.commit()

                success = cursor.rowcount > 0
                if success:
                    logger.info(f"Updated scenario: {scenario_id}")
                else:
                    logger.warning(f"No scenario found to update: {scenario_id}")

                return success

        except Exception as e:
            logger.error(f"Failed to update scenario {scenario_id}: {e}")
            raise

    def delete_scenario(self, scenario_id: str, user_id: str) -> bool:
        """Delete a budget scenario (with user verification)"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    DELETE FROM budget_scenarios
                    WHERE id = ? AND user_id = ?
                """, (scenario_id, user_id))

                conn.commit()

                success = cursor.rowcount > 0
                if success:
                    logger.info(f"Deleted scenario: {scenario_id}")
                else:
                    logger.warning(f"No scenario found to delete: {scenario_id}")

                return success

        except Exception as e:
            logger.error(f"Failed to delete scenario {scenario_id}: {e}")
            raise

    def search_scenarios(self, user_id: str, search_term: str,
                        filters: Dict[str, Any] = None) -> List[BudgetScenario]:
        """Search scenarios with filters"""
        try:
            with self.db_manager.get_connection() as conn:
                query = """
                    SELECT * FROM budget_scenarios
                    WHERE user_id = ? AND (
                        scenario_name LIKE ? OR
                        description LIKE ? OR
                        city LIKE ? OR
                        sector LIKE ?
                    )
                """

                search_pattern = f"%{search_term}%"
                params = [user_id, search_pattern, search_pattern, search_pattern, search_pattern]

                # Add filters
                if filters:
                    if 'city' in filters:
                        query += " AND city = ?"
                        params.append(filters['city'])
                    if 'sector' in filters:
                        query += " AND sector = ?"
                        params.append(filters['sector'])
                    if 'bank' in filters:
                        query += " AND bank = ?"
                        params.append(filters['bank'])
                    if 'is_favorite' in filters:
                        query += " AND is_favorite = ?"
                        params.append(filters['is_favorite'])

                query += " ORDER BY updated_at DESC LIMIT 50"

                cursor = conn.execute(query, params)
                rows = cursor.fetchall()

                return [self._row_to_scenario(row) for row in rows]

        except Exception as e:
            logger.error(f"Failed to search scenarios: {e}")
            raise

    def _row_to_scenario(self, row: sqlite3.Row) -> BudgetScenario:
        """Convert database row to BudgetScenario object"""
        return BudgetScenario(
            id=row['id'],
            user_id=row['user_id'],
            scenario_name=row['scenario_name'],
            description=row['description'],
            city=row['city'],
            sector=row['sector'],
            bank=row['bank'],
            campaign_type=row['campaign_type'],
            budget_allocated=row['budget_allocated'],
            client_count=row['client_count'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None,
            is_favorite=bool(row['is_favorite']),
            tags=row['tags'],
            metadata=row['metadata']
        )

class PredictionResultDAO:
    """Data Access Object for prediction results"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def create_prediction_result(self, result: PredictionResult) -> str:
        """Create a new prediction result"""
        try:
            with self.db_manager.get_connection() as conn:
                result_id = str(uuid.uuid4())

                conn.execute("""
                    INSERT INTO prediction_results (
                        id, scenario_id, user_id, request_id, input_data, predictions,
                        confidence_intervals, model_versions, processing_time_ms, success,
                        warnings, fallback_used, ip_address, user_agent
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    result_id, result.scenario_id, result.user_id, result.request_id,
                    result.input_data, result.predictions, result.confidence_intervals,
                    result.model_versions, result.processing_time_ms, result.success,
                    result.warnings, result.fallback_used, result.ip_address, result.user_agent
                ))

                conn.commit()
                logger.debug(f"Created prediction result: {result_id}")
                return result_id

        except Exception as e:
            logger.error(f"Failed to create prediction result: {e}")
            raise

    def get_prediction_result(self, result_id: str) -> Optional[PredictionResult]:
        """Get a prediction result by ID"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT * FROM prediction_results WHERE id = ?
                """, (result_id,))

                row = cursor.fetchone()
                if row:
                    return self._row_to_prediction_result(row)
                return None

        except Exception as e:
            logger.error(f"Failed to get prediction result {result_id}: {e}")
            raise

    def get_user_prediction_results(self, user_id: str, limit: int = 100,
                                   offset: int = 0, scenario_id: str = None) -> List[PredictionResult]:
        """Get prediction results for a specific user"""
        try:
            with self.db_manager.get_connection() as conn:
                query = """
                    SELECT * FROM prediction_results
                    WHERE user_id = ?
                """
                params = [user_id]

                if scenario_id:
                    query += " AND scenario_id = ?"
                    params.append(scenario_id)

                query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
                params.extend([limit, offset])

                cursor = conn.execute(query, params)
                rows = cursor.fetchall()

                return [self._row_to_prediction_result(row) for row in rows]

        except Exception as e:
            logger.error(f"Failed to get user prediction results for {user_id}: {e}")
            raise

    def get_prediction_statistics(self, user_id: str = None,
                                 days: int = 30) -> Dict[str, Any]:
        """Get prediction statistics"""
        try:
            with self.db_manager.get_connection() as conn:
                # Base query conditions
                where_conditions = ["created_at >= datetime('now', '-{} days')".format(days)]
                params = []

                if user_id:
                    where_conditions.append("user_id = ?")
                    params.append(user_id)

                where_clause = " AND ".join(where_conditions)

                # Get basic statistics
                cursor = conn.execute(f"""
                    SELECT
                        COUNT(*) as total_predictions,
                        COUNT(CASE WHEN success = 1 THEN 1 END) as successful_predictions,
                        COUNT(CASE WHEN fallback_used = 1 THEN 1 END) as fallback_predictions,
                        AVG(processing_time_ms) as avg_processing_time,
                        MIN(processing_time_ms) as min_processing_time,
                        MAX(processing_time_ms) as max_processing_time
                    FROM prediction_results
                    WHERE {where_clause}
                """, params)

                stats = dict(cursor.fetchone())

                # Get daily prediction counts
                cursor = conn.execute(f"""
                    SELECT
                        DATE(created_at) as prediction_date,
                        COUNT(*) as daily_count
                    FROM prediction_results
                    WHERE {where_clause}
                    GROUP BY DATE(created_at)
                    ORDER BY prediction_date DESC
                    LIMIT 30
                """, params)

                daily_stats = [dict(row) for row in cursor.fetchall()]
                stats['daily_predictions'] = daily_stats

                # Calculate success rate
                total = stats['total_predictions'] or 0
                successful = stats['successful_predictions'] or 0
                stats['success_rate'] = (successful / total) if total > 0 else 0

                return stats

        except Exception as e:
            logger.error(f"Failed to get prediction statistics: {e}")
            raise

    def cleanup_old_predictions(self, days_to_keep: int = 90) -> int:
        """Clean up old prediction results"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    DELETE FROM prediction_results
                    WHERE created_at < datetime('now', '-{} days')
                """.format(days_to_keep))

                conn.commit()
                deleted_count = cursor.rowcount

                if deleted_count > 0:
                    logger.info(f"Cleaned up {deleted_count} old prediction results")

                return deleted_count

        except Exception as e:
            logger.error(f"Failed to cleanup old predictions: {e}")
            raise

    def _row_to_prediction_result(self, row: sqlite3.Row) -> PredictionResult:
        """Convert database row to PredictionResult object"""
        return PredictionResult(
            id=row['id'],
            scenario_id=row['scenario_id'],
            user_id=row['user_id'],
            request_id=row['request_id'],
            input_data=row['input_data'],
            predictions=row['predictions'],
            confidence_intervals=row['confidence_intervals'],
            model_versions=row['model_versions'],
            processing_time_ms=row['processing_time_ms'],
            success=bool(row['success']),
            warnings=row['warnings'],
            fallback_used=bool(row['fallback_used']),
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            ip_address=row['ip_address'],
            user_agent=row['user_agent']
        )

class UserPreferenceDAO:
    """Data Access Object for user preferences"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def set_preference(self, user_id: str, key: str, value: Any,
                      preference_type: str = "string", description: str = "") -> str:
        """Set a user preference"""
        try:
            # Convert value to string based on type
            if preference_type == "json":
                value_str = json.dumps(value)
            elif preference_type == "boolean":
                value_str = str(bool(value)).lower()
            elif preference_type == "number":
                value_str = str(float(value))
            else:
                value_str = str(value)

            with self.db_manager.get_connection() as conn:
                # Use INSERT OR REPLACE for upsert behavior
                cursor = conn.execute("""
                    INSERT OR REPLACE INTO user_preferences (
                        id, user_id, preference_key, preference_value,
                        preference_type, description, created_at, updated_at
                    ) VALUES (
                        COALESCE((SELECT id FROM user_preferences WHERE user_id = ? AND preference_key = ?), ?),
                        ?, ?, ?, ?, ?,
                        COALESCE((SELECT created_at FROM user_preferences WHERE user_id = ? AND preference_key = ?), CURRENT_TIMESTAMP),
                        CURRENT_TIMESTAMP
                    )
                """, (
                    user_id, key, str(uuid.uuid4()),
                    user_id, key, value_str, preference_type, description,
                    user_id, key
                ))

                conn.commit()

                # Get the preference ID
                cursor = conn.execute("""
                    SELECT id FROM user_preferences WHERE user_id = ? AND preference_key = ?
                """, (user_id, key))

                preference_id = cursor.fetchone()['id']
                logger.debug(f"Set preference {key} for user {user_id}")
                return preference_id

        except Exception as e:
            logger.error(f"Failed to set preference {key} for user {user_id}: {e}")
            raise

    def get_preference(self, user_id: str, key: str, default_value: Any = None) -> Any:
        """Get a user preference"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT preference_value, preference_type FROM user_preferences
                    WHERE user_id = ? AND preference_key = ?
                """, (user_id, key))

                row = cursor.fetchone()
                if not row:
                    return default_value

                value_str = row['preference_value']
                preference_type = row['preference_type']

                # Convert value based on type
                if preference_type == "json":
                    return json.loads(value_str)
                elif preference_type == "boolean":
                    return value_str.lower() == "true"
                elif preference_type == "number":
                    return float(value_str)
                else:
                    return value_str

        except Exception as e:
            logger.error(f"Failed to get preference {key} for user {user_id}: {e}")
            return default_value

    def get_all_preferences(self, user_id: str) -> Dict[str, Any]:
        """Get all preferences for a user"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT preference_key, preference_value, preference_type
                    FROM user_preferences
                    WHERE user_id = ?
                    ORDER BY preference_key
                """, (user_id,))

                preferences = {}
                for row in cursor.fetchall():
                    key = row['preference_key']
                    value_str = row['preference_value']
                    preference_type = row['preference_type']

                    # Convert value based on type
                    if preference_type == "json":
                        preferences[key] = json.loads(value_str)
                    elif preference_type == "boolean":
                        preferences[key] = value_str.lower() == "true"
                    elif preference_type == "number":
                        preferences[key] = float(value_str)
                    else:
                        preferences[key] = value_str

                return preferences

        except Exception as e:
            logger.error(f"Failed to get preferences for user {user_id}: {e}")
            return {}

    def delete_preference(self, user_id: str, key: str) -> bool:
        """Delete a user preference"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    DELETE FROM user_preferences
                    WHERE user_id = ? AND preference_key = ?
                """, (user_id, key))

                conn.commit()

                success = cursor.rowcount > 0
                if success:
                    logger.debug(f"Deleted preference {key} for user {user_id}")

                return success

        except Exception as e:
            logger.error(f"Failed to delete preference {key} for user {user_id}: {e}")
            raise

class DataExportManager:
    """Manager for data export and import functionality"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.export_dir = Path("exports")
        self.export_dir.mkdir(exist_ok=True)

    def export_user_data(self, user_id: str, export_format: str = "json",
                        include_predictions: bool = True,
                        date_range: Tuple[datetime, datetime] = None) -> Dict[str, Any]:
        """Export all user data"""
        try:
            export_id = str(uuid.uuid4())
            export_data = {
                'export_id': export_id,
                'user_id': user_id,
                'export_timestamp': datetime.now().isoformat(),
                'export_format': export_format,
                'data': {}
            }

            # Export scenarios
            scenario_dao = BudgetScenarioDAO(self.db_manager)
            scenarios = scenario_dao.get_user_scenarios(user_id, limit=1000)
            export_data['data']['scenarios'] = [asdict(scenario) for scenario in scenarios]

            # Export preferences
            preference_dao = UserPreferenceDAO(self.db_manager)
            preferences = preference_dao.get_all_preferences(user_id)
            export_data['data']['preferences'] = preferences

            # Export predictions if requested
            if include_predictions:
                prediction_dao = PredictionResultDAO(self.db_manager)
                predictions = prediction_dao.get_user_prediction_results(user_id, limit=5000)

                # Filter by date range if provided
                if date_range:
                    start_date, end_date = date_range
                    predictions = [
                        p for p in predictions
                        if p.created_at and start_date <= p.created_at <= end_date
                    ]

                export_data['data']['predictions'] = [asdict(prediction) for prediction in predictions]

            # Generate filename and save
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"user_data_{user_id}_{timestamp}.{export_format}"
            file_path = self.export_dir / filename

            if export_format == "json":
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, default=str)
            else:
                raise ValueError(f"Unsupported export format: {export_format}")

            # Log export
            self._log_export(user_id, "user_data", filename, file_path.stat().st_size,
                           len(export_data['data']['scenarios']) +
                           len(export_data['data'].get('predictions', [])), export_format)

            logger.info(f"Exported user data for {user_id} to {filename}")

            return {
                'export_id': export_id,
                'filename': filename,
                'file_path': str(file_path),
                'file_size': file_path.stat().st_size,
                'record_count': len(export_data['data']['scenarios']) + len(export_data['data'].get('predictions', []))
            }

        except Exception as e:
            logger.error(f"Failed to export user data for {user_id}: {e}")
            raise

    def _log_export(self, user_id: str, export_type: str, filename: str,
                   file_size: int, record_count: int, export_format: str):
        """Log export operation"""
        try:
            with self.db_manager.get_connection() as conn:
                conn.execute("""
                    INSERT INTO export_logs (
                        user_id, export_type, file_name, file_size,
                        record_count, export_format, completed_at, status
                    ) VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, 'completed')
                """, (user_id, export_type, filename, file_size, record_count, export_format))

                conn.commit()

        except Exception as e:
            logger.error(f"Failed to log export: {e}")

class BackupManager:
    """Manager for database backup and restore operations"""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)

    def create_backup(self, compress: bool = True) -> Dict[str, Any]:
        """Create a database backup"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"budget_elasticity_backup_{timestamp}.db"

            if compress:
                backup_filename += ".gz"

            backup_path = self.backup_dir / backup_filename

            # Create backup
            with self.db_manager.get_connection() as source_conn:
                if compress:
                    # Create compressed backup
                    with gzip.open(backup_path, 'wb') as gz_file:
                        for line in source_conn.iterdump():
                            gz_file.write(f"{line}\n".encode('utf-8'))
                else:
                    # Create uncompressed backup
                    backup_conn = sqlite3.connect(str(backup_path))
                    source_conn.backup(backup_conn)
                    backup_conn.close()

            # Update system metadata
            with self.db_manager.get_connection() as conn:
                conn.execute("""
                    UPDATE system_metadata
                    SET value = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE key = 'last_backup'
                """, (datetime.now().isoformat(),))
                conn.commit()

            backup_info = {
                'filename': backup_filename,
                'file_path': str(backup_path),
                'file_size': backup_path.stat().st_size,
                'compressed': compress,
                'created_at': datetime.now().isoformat()
            }

            logger.info(f"Created database backup: {backup_filename}")
            return backup_info

        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            raise

    def restore_backup(self, backup_path: str) -> bool:
        """Restore database from backup"""
        try:
            backup_file = Path(backup_path)
            if not backup_file.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_path}")

            # Create backup of current database before restore
            current_backup = self.create_backup(compress=True)
            logger.info(f"Created safety backup: {current_backup['filename']}")

            # Restore from backup
            if backup_path.endswith('.gz'):
                # Restore from compressed backup
                temp_db_path = self.db_manager.db_path.with_suffix('.temp.db')

                with gzip.open(backup_path, 'rt', encoding='utf-8') as gz_file:
                    temp_conn = sqlite3.connect(str(temp_db_path))
                    temp_conn.executescript(gz_file.read())
                    temp_conn.close()

                # Replace current database
                shutil.move(str(temp_db_path), str(self.db_manager.db_path))
            else:
                # Restore from uncompressed backup
                shutil.copy2(backup_path, str(self.db_manager.db_path))

            logger.info(f"Restored database from backup: {backup_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to restore backup: {e}")
            raise

    def cleanup_old_backups(self, days_to_keep: int = 30) -> int:
        """Clean up old backup files"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            deleted_count = 0

            for backup_file in self.backup_dir.glob("budget_elasticity_backup_*.db*"):
                if backup_file.stat().st_mtime < cutoff_date.timestamp():
                    backup_file.unlink()
                    deleted_count += 1
                    logger.debug(f"Deleted old backup: {backup_file.name}")

            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} old backup files")

            return deleted_count

        except Exception as e:
            logger.error(f"Failed to cleanup old backups: {e}")
            return 0

    def list_backups(self) -> List[Dict[str, Any]]:
        """List available backup files"""
        try:
            backups = []

            for backup_file in sorted(self.backup_dir.glob("budget_elasticity_backup_*.db*")):
                stat = backup_file.stat()
                backups.append({
                    'filename': backup_file.name,
                    'file_path': str(backup_file),
                    'file_size': stat.st_size,
                    'compressed': backup_file.suffix == '.gz',
                    'created_at': datetime.fromtimestamp(stat.st_mtime).isoformat()
                })

            return backups

        except Exception as e:
            logger.error(f"Failed to list backups: {e}")
            return []

class DatabaseService:
    """
    Main service class that provides high-level database operations
    """

    def __init__(self, db_path: str = "database/budget_elasticity.db"):
        self.db_manager = DatabaseManager(db_path)
        self.scenario_dao = BudgetScenarioDAO(self.db_manager)
        self.prediction_dao = PredictionResultDAO(self.db_manager)
        self.preference_dao = UserPreferenceDAO(self.db_manager)
        self.export_manager = DataExportManager(self.db_manager)
        self.backup_manager = BackupManager(self.db_manager)

        logger.info("DatabaseService initialized successfully")

    def get_system_info(self) -> Dict[str, Any]:
        """Get system information and statistics"""
        try:
            with self.db_manager.get_connection() as conn:
                # Get system metadata
                cursor = conn.execute("SELECT key, value FROM system_metadata")
                metadata = {row['key']: row['value'] for row in cursor.fetchall()}

                # Get table statistics
                tables = ['budget_scenarios', 'prediction_results', 'user_preferences', 'export_logs']
                table_stats = {}

                for table in tables:
                    cursor = conn.execute(f"SELECT COUNT(*) as count FROM {table}")
                    table_stats[table] = cursor.fetchone()['count']

                # Get database file size
                db_size = self.db_manager.db_path.stat().st_size if self.db_manager.db_path.exists() else 0

                return {
                    'database_path': str(self.db_manager.db_path),
                    'database_size_bytes': db_size,
                    'system_metadata': metadata,
                    'table_statistics': table_stats,
                    'last_updated': datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f"Failed to get system info: {e}")
            raise

    def perform_maintenance(self) -> Dict[str, Any]:
        """Perform database maintenance operations"""
        try:
            maintenance_results = {
                'started_at': datetime.now().isoformat(),
                'operations': {}
            }

            # Vacuum database
            with self.db_manager.get_connection() as conn:
                conn.execute("VACUUM")
                maintenance_results['operations']['vacuum'] = 'completed'

            # Analyze database for query optimization
            with self.db_manager.get_connection() as conn:
                conn.execute("ANALYZE")
                maintenance_results['operations']['analyze'] = 'completed'

            # Clean up old predictions (keep last 90 days)
            deleted_predictions = self.prediction_dao.cleanup_old_predictions(days_to_keep=90)
            maintenance_results['operations']['cleanup_predictions'] = {
                'deleted_count': deleted_predictions
            }

            # Clean up old backups (keep last 30 days)
            deleted_backups = self.backup_manager.cleanup_old_backups(days_to_keep=30)
            maintenance_results['operations']['cleanup_backups'] = {
                'deleted_count': deleted_backups
            }

            # Create backup
            backup_info = self.backup_manager.create_backup(compress=True)
            maintenance_results['operations']['backup'] = backup_info

            maintenance_results['completed_at'] = datetime.now().isoformat()
            maintenance_results['status'] = 'success'

            logger.info("Database maintenance completed successfully")
            return maintenance_results

        except Exception as e:
            logger.error(f"Database maintenance failed: {e}")
            maintenance_results['status'] = 'failed'
            maintenance_results['error'] = str(e)
            maintenance_results['completed_at'] = datetime.now().isoformat()
            return maintenance_results

# Global database service instance
database_service = None

def initialize_database_service(db_path: str = "database/budget_elasticity.db") -> DatabaseService:
    """Initialize the global database service"""
    global database_service

    try:
        database_service = DatabaseService(db_path)
        logger.info("✅ Database service initialized successfully")
        return database_service
    except Exception as e:
        logger.error(f"❌ Failed to initialize database service: {e}")
        raise

def get_database_service() -> Optional[DatabaseService]:
    """Get the global database service instance"""
    return database_service

if __name__ == "__main__":
    # Test the database system
    print("🧪 Testing Database Management System...")

    try:
        # Initialize service
        db_service = initialize_database_service("test_budget_elasticity.db")
        print("✅ Database service initialized")

        # Test scenario creation
        test_scenario = BudgetScenario(
            user_id="test_user",
            scenario_name="Test Scenario",
            description="Test scenario for validation",
            city="Casablanca",
            sector="Technology",
            bank="BMCE",
            campaign_type="Email",
            budget_allocated=5000.0,
            client_count=1000,
            tags='["test", "validation"]'
        )

        scenario_id = db_service.scenario_dao.create_scenario(test_scenario)
        print(f"✅ Created test scenario: {scenario_id}")

        # Test system info
        system_info = db_service.get_system_info()
        print(f"📊 Database size: {system_info['database_size_bytes']} bytes")
        print(f"📊 Scenarios: {system_info['table_statistics']['budget_scenarios']}")

        # Test backup
        backup_info = db_service.backup_manager.create_backup()
        print(f"💾 Created backup: {backup_info['filename']}")

        print("🎉 Database system test completed successfully!")

    except Exception as e:
        print(f"❌ Database system test failed: {e}")
        raise
