#!/usr/bin/env python3
"""
Flask Database Integration Module

This module provides seamless integration between the database management system
and Flask application, including route handlers, API endpoints, and middleware.

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import json
import logging
from datetime import datetime, timedelta
from functools import wraps
from typing import Dict, Any, Optional, List
from flask import request, jsonify, session, current_app, g

try:
    from .budget_elasticity_db import (
        DatabaseService, BudgetScenario, PredictionResult, UserPreference,
        initialize_database_service, get_database_service
    )
    from .migrations import run_migrations
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import database modules: {e}")
    DATABASE_AVAILABLE = False

logger = logging.getLogger(__name__)

class FlaskDatabaseIntegration:
    """Flask integration for database management system"""
    
    def __init__(self, app=None):
        self.app = app
        self.database_service = None
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize the Flask app with database service"""
        if not DATABASE_AVAILABLE:
            logger.warning("Database modules not available, skipping database integration")
            return
        
        self.app = app
        
        # Configuration
        app.config.setdefault('DATABASE_PATH', 'database/budget_elasticity.db')
        app.config.setdefault('DATABASE_AUTO_MIGRATE', True)
        app.config.setdefault('DATABASE_BACKUP_ENABLED', True)
        app.config.setdefault('DATABASE_CLEANUP_ENABLED', True)
        
        # Initialize database service
        db_path = app.config['DATABASE_PATH']
        
        try:
            # Run migrations if enabled
            if app.config['DATABASE_AUTO_MIGRATE']:
                migration_success = run_migrations(db_path)
                if migration_success:
                    logger.info("✅ Database migrations completed")
                else:
                    logger.warning("⚠️  Database migrations had issues")
            
            # Initialize database service
            self.database_service = initialize_database_service(db_path)
            logger.info("✅ Database service integrated with Flask app")
            
            # Register routes
            self._register_database_routes(app)
            
            # Register request handlers
            app.before_request(self._before_request)
            app.teardown_appcontext(self._teardown)
            
        except Exception as e:
            logger.error(f"❌ Failed to integrate database service: {e}")
            raise
    
    def _register_database_routes(self, app):
        """Register database management routes"""
        
        @app.route('/api/database/status', methods=['GET'])
        def database_status():
            """Get database status and statistics"""
            try:
                if not self.database_service:
                    return jsonify({
                        'success': False,
                        'error': 'Database service not available'
                    }), 503
                
                system_info = self.database_service.get_system_info()
                
                return jsonify({
                    'success': True,
                    'status': system_info,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                logger.error(f"Error getting database status: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/database/maintenance', methods=['POST'])
        def database_maintenance():
            """Perform database maintenance"""
            try:
                if not self.database_service:
                    return jsonify({
                        'success': False,
                        'error': 'Database service not available'
                    }), 503
                
                # Check if user is authorized (you may want to add proper auth)
                if 'user_id' not in session:
                    return jsonify({
                        'success': False,
                        'error': 'Authentication required'
                    }), 401
                
                maintenance_result = self.database_service.perform_maintenance()
                
                return jsonify({
                    'success': True,
                    'maintenance_result': maintenance_result,
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                logger.error(f"Error performing database maintenance: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/scenarios', methods=['GET'])
        def get_user_scenarios():
            """Get user scenarios"""
            try:
                if not self.database_service:
                    return jsonify({
                        'success': False,
                        'error': 'Database service not available'
                    }), 503
                
                user_id = session.get('user_id')
                if not user_id:
                    return jsonify({
                        'success': False,
                        'error': 'Authentication required'
                    }), 401
                
                # Get query parameters
                limit = min(int(request.args.get('limit', 50)), 100)
                offset = int(request.args.get('offset', 0))
                favorites_only = request.args.get('favorites_only', 'false').lower() == 'true'
                
                scenarios = self.database_service.scenario_dao.get_user_scenarios(
                    user_id, limit=limit, offset=offset, favorites_only=favorites_only
                )
                
                # Convert to dict for JSON serialization
                scenarios_data = []
                for scenario in scenarios:
                    scenario_dict = {
                        'id': scenario.id,
                        'scenario_name': scenario.scenario_name,
                        'description': scenario.description,
                        'city': scenario.city,
                        'sector': scenario.sector,
                        'bank': scenario.bank,
                        'campaign_type': scenario.campaign_type,
                        'budget_allocated': scenario.budget_allocated,
                        'client_count': scenario.client_count,
                        'created_at': scenario.created_at.isoformat() if scenario.created_at else None,
                        'updated_at': scenario.updated_at.isoformat() if scenario.updated_at else None,
                        'is_favorite': scenario.is_favorite,
                        'tags': json.loads(scenario.tags) if scenario.tags else [],
                        'metadata': json.loads(scenario.metadata) if scenario.metadata else {}
                    }
                    scenarios_data.append(scenario_dict)
                
                return jsonify({
                    'success': True,
                    'scenarios': scenarios_data,
                    'count': len(scenarios_data),
                    'limit': limit,
                    'offset': offset
                })
                
            except Exception as e:
                logger.error(f"Error getting user scenarios: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/scenarios', methods=['POST'])
        def create_scenario():
            """Create a new scenario"""
            try:
                if not self.database_service:
                    return jsonify({
                        'success': False,
                        'error': 'Database service not available'
                    }), 503
                
                user_id = session.get('user_id')
                if not user_id:
                    return jsonify({
                        'success': False,
                        'error': 'Authentication required'
                    }), 401
                
                data = request.get_json()
                if not data:
                    return jsonify({
                        'success': False,
                        'error': 'No data provided'
                    }), 400
                
                # Validate required fields
                required_fields = [
                    'scenario_name', 'city', 'sector', 'bank', 
                    'campaign_type', 'budget_allocated', 'client_count'
                ]
                
                for field in required_fields:
                    if field not in data:
                        return jsonify({
                            'success': False,
                            'error': f'Missing required field: {field}'
                        }), 400
                
                # Create scenario object
                scenario = BudgetScenario(
                    user_id=user_id,
                    scenario_name=data['scenario_name'],
                    description=data.get('description', ''),
                    city=data['city'],
                    sector=data['sector'],
                    bank=data['bank'],
                    campaign_type=data['campaign_type'],
                    budget_allocated=float(data['budget_allocated']),
                    client_count=int(data['client_count']),
                    is_favorite=data.get('is_favorite', False),
                    tags=json.dumps(data.get('tags', [])),
                    metadata=json.dumps(data.get('metadata', {}))
                )
                
                scenario_id = self.database_service.scenario_dao.create_scenario(scenario)
                
                return jsonify({
                    'success': True,
                    'scenario_id': scenario_id,
                    'message': 'Scenario created successfully'
                }), 201
                
            except ValueError as e:
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 400
            except Exception as e:
                logger.error(f"Error creating scenario: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/scenarios/<scenario_id>', methods=['PUT'])
        def update_scenario(scenario_id):
            """Update a scenario"""
            try:
                if not self.database_service:
                    return jsonify({
                        'success': False,
                        'error': 'Database service not available'
                    }), 503
                
                user_id = session.get('user_id')
                if not user_id:
                    return jsonify({
                        'success': False,
                        'error': 'Authentication required'
                    }), 401
                
                data = request.get_json()
                if not data:
                    return jsonify({
                        'success': False,
                        'error': 'No data provided'
                    }), 400
                
                # Verify scenario belongs to user
                scenario = self.database_service.scenario_dao.get_scenario(scenario_id)
                if not scenario or scenario.user_id != user_id:
                    return jsonify({
                        'success': False,
                        'error': 'Scenario not found or access denied'
                    }), 404
                
                # Prepare updates
                updates = {}
                updatable_fields = [
                    'scenario_name', 'description', 'city', 'sector', 'bank',
                    'campaign_type', 'budget_allocated', 'client_count', 'is_favorite'
                ]
                
                for field in updatable_fields:
                    if field in data:
                        if field in ['budget_allocated']:
                            updates[field] = float(data[field])
                        elif field in ['client_count']:
                            updates[field] = int(data[field])
                        elif field in ['is_favorite']:
                            updates[field] = bool(data[field])
                        else:
                            updates[field] = data[field]
                
                if 'tags' in data:
                    updates['tags'] = json.dumps(data['tags'])
                
                if 'metadata' in data:
                    updates['metadata'] = json.dumps(data['metadata'])
                
                success = self.database_service.scenario_dao.update_scenario(scenario_id, updates)
                
                if success:
                    return jsonify({
                        'success': True,
                        'message': 'Scenario updated successfully'
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Failed to update scenario'
                    }), 400
                
            except Exception as e:
                logger.error(f"Error updating scenario: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/scenarios/<scenario_id>', methods=['DELETE'])
        def delete_scenario(scenario_id):
            """Delete a scenario"""
            try:
                if not self.database_service:
                    return jsonify({
                        'success': False,
                        'error': 'Database service not available'
                    }), 503
                
                user_id = session.get('user_id')
                if not user_id:
                    return jsonify({
                        'success': False,
                        'error': 'Authentication required'
                    }), 401
                
                success = self.database_service.scenario_dao.delete_scenario(scenario_id, user_id)
                
                if success:
                    return jsonify({
                        'success': True,
                        'message': 'Scenario deleted successfully'
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Scenario not found or access denied'
                    }), 404
                
            except Exception as e:
                logger.error(f"Error deleting scenario: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
    
    def _before_request(self):
        """Before request handler"""
        # Store database service in Flask's g object for easy access
        g.database_service = self.database_service
    
    def _teardown(self, exception):
        """Cleanup on app context teardown"""
        pass

def log_prediction_to_database(user_id: str, request_data: Dict[str, Any], 
                              prediction_result: Any, request_id: str = None,
                              scenario_id: str = None) -> Optional[str]:
    """
    Log prediction result to database
    
    Args:
        user_id: User ID
        request_data: Original request data
        prediction_result: Prediction result object
        request_id: Optional request ID
        scenario_id: Optional scenario ID
        
    Returns:
        Prediction result ID if successful, None otherwise
    """
    try:
        database_service = get_database_service()
        if not database_service:
            logger.warning("Database service not available for prediction logging")
            return None
        
        # Get request info
        ip_address = request.remote_addr if request else ""
        user_agent = request.headers.get('User-Agent', '') if request else ""
        
        # Create prediction result record
        prediction_record = PredictionResult(
            scenario_id=scenario_id or "",
            user_id=user_id,
            request_id=request_id or f"req_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            input_data=json.dumps(request_data),
            predictions=json.dumps(getattr(prediction_result, 'predictions', {})),
            confidence_intervals=json.dumps(getattr(prediction_result, 'confidence_intervals', {})),
            model_versions=json.dumps(getattr(prediction_result, 'model_versions', {})),
            processing_time_ms=getattr(prediction_result, 'processing_time_ms', 0.0),
            success=getattr(prediction_result, 'success', True),
            warnings=json.dumps(getattr(prediction_result, 'warnings', [])),
            fallback_used=getattr(prediction_result, 'fallback_used', False),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        result_id = database_service.prediction_dao.create_prediction_result(prediction_record)
        logger.debug(f"Logged prediction to database: {result_id}")
        return result_id
        
    except Exception as e:
        logger.error(f"Failed to log prediction to database: {e}")
        return None

def get_user_preference(user_id: str, key: str, default_value: Any = None) -> Any:
    """
    Get user preference from database
    
    Args:
        user_id: User ID
        key: Preference key
        default_value: Default value if preference not found
        
    Returns:
        Preference value or default
    """
    try:
        database_service = get_database_service()
        if not database_service:
            return default_value
        
        return database_service.preference_dao.get_preference(user_id, key, default_value)
        
    except Exception as e:
        logger.error(f"Failed to get user preference {key}: {e}")
        return default_value

def set_user_preference(user_id: str, key: str, value: Any, 
                       preference_type: str = "string", description: str = "") -> bool:
    """
    Set user preference in database
    
    Args:
        user_id: User ID
        key: Preference key
        value: Preference value
        preference_type: Type of preference (string, json, boolean, number)
        description: Optional description
        
    Returns:
        True if successful, False otherwise
    """
    try:
        database_service = get_database_service()
        if not database_service:
            return False
        
        database_service.preference_dao.set_preference(
            user_id, key, value, preference_type, description
        )
        return True
        
    except Exception as e:
        logger.error(f"Failed to set user preference {key}: {e}")
        return False

# Global integration instance
flask_database_integration = FlaskDatabaseIntegration()

def init_database_integration(app):
    """
    Initialize database integration with Flask app
    
    Args:
        app: Flask application instance
    """
    flask_database_integration.init_app(app)
    logger.info("Flask database integration initialized")
