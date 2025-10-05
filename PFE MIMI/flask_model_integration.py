#!/usr/bin/env python3
"""
Flask Model Integration Module

This module provides seamless integration between the ModelService and Flask application,
including route decorators, error handling, and monitoring endpoints.

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import json
import time
import logging
from functools import wraps
from datetime import datetime
from typing import Dict, Any, Optional, Callable
from flask import request, jsonify, current_app

from model_service import (
    initialize_model_service, 
    get_model_service, 
    predict_elasticity,
    get_service_status,
    perform_health_check
)

logger = logging.getLogger(__name__)

class FlaskModelIntegration:
    """Flask integration for ModelService"""
    
    def __init__(self, app=None):
        self.app = app
        self.model_service = None
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize the Flask app with model service"""
        self.app = app
        
        # Configuration
        app.config.setdefault('MODEL_SERVICE_MODELS_DIR', 'models')
        app.config.setdefault('MODEL_SERVICE_CACHE_SIZE', 1000)
        app.config.setdefault('MODEL_SERVICE_CACHE_TTL', 3600)
        app.config.setdefault('MODEL_SERVICE_AUTO_RELOAD', True)
        
        # Initialize model service
        models_dir = app.config['MODEL_SERVICE_MODELS_DIR']
        cache_size = app.config['MODEL_SERVICE_CACHE_SIZE']
        cache_ttl = app.config['MODEL_SERVICE_CACHE_TTL']
        
        success = initialize_model_service(
            models_dir=models_dir,
            cache_size=cache_size,
            cache_ttl=cache_ttl
        )
        
        if success:
            self.model_service = get_model_service()
            logger.info("✅ ModelService integrated with Flask app")
        else:
            logger.error("❌ Failed to integrate ModelService with Flask app")
        
        # Register routes
        self._register_monitoring_routes(app)
        
        # Register teardown handler
        app.teardown_appcontext(self._teardown)
    
    def _register_monitoring_routes(self, app):
        """Register model monitoring and management routes"""
        
        @app.route('/api/model/status', methods=['GET'])
        def model_status():
            """Get model service status"""
            try:
                status = get_service_status()
                return jsonify({
                    'success': True,
                    'status': status,
                    'timestamp': datetime.now().isoformat()
                })
            except Exception as e:
                logger.error(f"Error getting model status: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/model/health', methods=['GET'])
        def model_health():
            """Perform model service health check"""
            try:
                health = perform_health_check()
                status_code = 200
                
                if health['status'] == 'unhealthy':
                    status_code = 503
                elif health['status'] == 'degraded':
                    status_code = 200  # Still functional
                
                return jsonify({
                    'success': True,
                    'health': health,
                    'timestamp': datetime.now().isoformat()
                }), status_code
                
            except Exception as e:
                logger.error(f"Error performing health check: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/model/cache/clear', methods=['POST'])
        def clear_model_cache():
            """Clear model prediction cache"""
            try:
                if self.model_service:
                    self.model_service.clear_cache()
                    return jsonify({
                        'success': True,
                        'message': 'Cache cleared successfully',
                        'timestamp': datetime.now().isoformat()
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'ModelService not available'
                    }), 503
                    
            except Exception as e:
                logger.error(f"Error clearing cache: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/model/reload/<model_name>', methods=['POST'])
        def reload_model(model_name):
            """Reload a specific model"""
            try:
                if self.model_service:
                    success = self.model_service.reload_model(model_name)
                    if success:
                        return jsonify({
                            'success': True,
                            'message': f'Model {model_name} reloaded successfully',
                            'timestamp': datetime.now().isoformat()
                        })
                    else:
                        return jsonify({
                            'success': False,
                            'error': f'Failed to reload model {model_name}'
                        }), 400
                else:
                    return jsonify({
                        'success': False,
                        'error': 'ModelService not available'
                    }), 503
                    
            except Exception as e:
                logger.error(f"Error reloading model {model_name}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @app.route('/api/model/metadata/export', methods=['GET'])
        def export_model_metadata():
            """Export model metadata"""
            try:
                if self.model_service:
                    metadata = self.model_service.export_model_metadata()
                    return jsonify({
                        'success': True,
                        'metadata': metadata,
                        'timestamp': datetime.now().isoformat()
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'ModelService not available'
                    }), 503
                    
            except Exception as e:
                logger.error(f"Error exporting metadata: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
    
    def _teardown(self, exception):
        """Cleanup on app context teardown"""
        pass

def with_model_prediction(use_cache: bool = True, 
                         validate_input: bool = True,
                         log_requests: bool = True):
    """
    Decorator for routes that need model predictions
    
    Args:
        use_cache: Whether to use prediction caching
        validate_input: Whether to validate input data
        log_requests: Whether to log prediction requests
    
    Returns:
        Decorator function
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            start_time = time.time()
            
            try:
                # Get request data
                if request.is_json:
                    input_data = request.get_json()
                else:
                    input_data = request.form.to_dict()
                
                if not input_data:
                    return jsonify({
                        'success': False,
                        'error': 'No input data provided',
                        'code': 'NO_INPUT_DATA'
                    }), 400
                
                # Make prediction
                prediction_result = predict_elasticity(input_data, use_cache=use_cache)
                
                # Log request if enabled
                if log_requests:
                    processing_time = (time.time() - start_time) * 1000
                    logger.info(f"Prediction request: success={prediction_result.success}, "
                              f"time={processing_time:.2f}ms, fallback={prediction_result.fallback_used}")
                
                # Add prediction result to kwargs
                kwargs['prediction_result'] = prediction_result
                kwargs['input_data'] = input_data
                
                return f(*args, **kwargs)
                
            except Exception as e:
                logger.error(f"Error in model prediction decorator: {e}")
                return jsonify({
                    'success': False,
                    'error': f'Prediction error: {str(e)}',
                    'code': 'PREDICTION_ERROR'
                }), 500
        
        return decorated_function
    return decorator

def require_model_service(f: Callable) -> Callable:
    """
    Decorator to ensure model service is available
    
    Args:
        f: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        model_service = get_model_service()
        if model_service is None:
            return jsonify({
                'success': False,
                'error': 'Model service not available',
                'code': 'SERVICE_UNAVAILABLE'
            }), 503
        
        kwargs['model_service'] = model_service
        return f(*args, **kwargs)
    
    return decorated_function

def model_performance_monitor(f: Callable) -> Callable:
    """
    Decorator to monitor model performance
    
    Args:
        f: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = f(*args, **kwargs)
            
            # Log successful request
            processing_time = (time.time() - start_time) * 1000
            logger.debug(f"Route {f.__name__} completed in {processing_time:.2f}ms")
            
            return result
            
        except Exception as e:
            # Log error
            processing_time = (time.time() - start_time) * 1000
            logger.error(f"Route {f.__name__} failed after {processing_time:.2f}ms: {e}")
            raise
    
    return decorated_function

# Utility functions for Flask integration

def get_prediction_summary(prediction_result) -> Dict[str, Any]:
    """
    Create a summary of prediction results for API responses
    
    Args:
        prediction_result: PredictionResult object
        
    Returns:
        Dict containing prediction summary
    """
    if not prediction_result.success:
        return {
            'success': False,
            'error': 'Prediction failed',
            'warnings': prediction_result.warnings
        }
    
    return {
        'success': True,
        'predictions': prediction_result.predictions,
        'confidence_intervals': prediction_result.confidence_intervals,
        'model_versions': prediction_result.model_versions,
        'processing_time_ms': prediction_result.processing_time_ms,
        'warnings': prediction_result.warnings,
        'fallback_used': prediction_result.fallback_used,
        'timestamp': datetime.now().isoformat()
    }

def validate_prediction_input(data: Dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Validate input data for predictions
    
    Args:
        data: Input data dictionary
        
    Returns:
        Tuple of (is_valid, error_messages)
    """
    model_service = get_model_service()
    if model_service:
        return model_service.validate_input_data(data)
    else:
        return False, ["Model service not available"]

def create_error_response(error_message: str, error_code: str = "UNKNOWN_ERROR", 
                         status_code: int = 500) -> tuple:
    """
    Create standardized error response
    
    Args:
        error_message: Human-readable error message
        error_code: Machine-readable error code
        status_code: HTTP status code
        
    Returns:
        Tuple of (response, status_code)
    """
    return jsonify({
        'success': False,
        'error': error_message,
        'code': error_code,
        'timestamp': datetime.now().isoformat()
    }), status_code

# Global integration instance
flask_model_integration = FlaskModelIntegration()

def init_model_integration(app):
    """
    Initialize model integration with Flask app
    
    Args:
        app: Flask application instance
    """
    flask_model_integration.init_app(app)
    logger.info("Flask model integration initialized")
