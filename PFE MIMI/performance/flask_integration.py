#!/usr/bin/env python3
"""
Flask Integration for Performance Optimization System

This module provides seamless integration of performance optimization
with the Flask application including:
- Automatic performance monitoring
- Request/response optimization
- Database query optimization
- Caching middleware
- Performance metrics endpoints

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import time
import functools
from typing import Any, Dict, Optional, Callable
from datetime import datetime
from flask import Flask, request, jsonify, g
import threading

from .optimization import PerformanceOptimizer, PerformanceConfig, get_performance_optimizer
from .monitoring import PerformanceMonitor, get_performance_monitor, PerformanceTimer
from .compression import CompressionMiddleware, ResponseCompressor
from .caching import CacheManager
from .database_optimizer import DatabaseOptimizer, get_database_optimizer

logger = logging.getLogger(__name__)


class FlaskPerformanceIntegration:
    """
    Flask integration for performance optimization system
    """
    
    def __init__(self, app: Optional[Flask] = None, config: Optional[PerformanceConfig] = None):
        """
        Initialize Flask performance integration
        
        Args:
            app: Flask application instance
            config: Performance configuration
        """
        self.app = app
        self.config = config or PerformanceConfig()
        self.performance_optimizer = None
        self.compression_middleware = None
        self.request_start_times = {}
        
        if app:
            self.init_app(app)
    
    def init_app(self, app: Flask):
        """Initialize with Flask application"""
        self.app = app
        
        # Store reference in app
        app.extensions = getattr(app, 'extensions', {})
        app.extensions['performance'] = self
        
        # Initialize performance optimizer
        self._initialize_performance_optimizer()
        
        # Setup request/response hooks
        self._setup_request_hooks()
        
        # Setup compression middleware
        self._setup_compression()
        
        # Register performance routes
        self._register_performance_routes()
        
        logger.info("Flask performance integration initialized")
    
    def _initialize_performance_optimizer(self):
        """Initialize the performance optimizer"""
        try:
            from .optimization import initialize_performance_optimizer
            
            success = initialize_performance_optimizer(self.config)
            if success:
                self.performance_optimizer = get_performance_optimizer()
                logger.info("✅ Performance optimizer integrated with Flask")
            else:
                logger.warning("⚠️  Performance optimizer initialization failed")
                
        except Exception as e:
            logger.error(f"❌ Error initializing performance optimizer: {e}")
    
    def _setup_request_hooks(self):
        """Setup Flask request/response hooks for monitoring"""
        
        @self.app.before_request
        def before_request():
            """Record request start time and setup monitoring"""
            g.request_start_time = time.time()
            g.request_id = id(request)
            
            # Store in thread-local storage for monitoring
            self.request_start_times[g.request_id] = g.request_start_time
            
            # Log request details
            logger.debug(f"Request started: {request.method} {request.path}")
        
        @self.app.after_request
        def after_request(response):
            """Record request completion and performance metrics"""
            try:
                # Calculate request duration
                start_time = getattr(g, 'request_start_time', time.time())
                duration = time.time() - start_time
                
                # Record performance metrics
                monitor = get_performance_monitor()
                if monitor:
                    # Record request time
                    monitor.record_request_time(duration, request.endpoint or request.path)
                    
                    # Record response size
                    response_size = len(response.get_data())
                    monitor.record_metric(
                        'response_size',
                        response_size,
                        category='api',
                        tags={
                            'endpoint': request.endpoint or request.path,
                            'method': request.method,
                            'status_code': str(response.status_code)
                        }
                    )
                
                # Add performance headers
                response.headers['X-Response-Time'] = f"{duration:.3f}s"
                response.headers['X-Request-ID'] = str(getattr(g, 'request_id', ''))
                
                # Cleanup
                request_id = getattr(g, 'request_id', None)
                if request_id and request_id in self.request_start_times:
                    del self.request_start_times[request_id]
                
                logger.debug(f"Request completed: {request.method} {request.path} "
                           f"({response.status_code}) in {duration:.3f}s")
                
                return response
                
            except Exception as e:
                logger.error(f"Error in after_request hook: {e}")
                return response
        
        @self.app.teardown_appcontext
        def teardown_request(exception):
            """Cleanup request context"""
            if exception:
                logger.error(f"Request failed with exception: {exception}")
                
                # Record error metric
                monitor = get_performance_monitor()
                if monitor:
                    monitor.record_metric(
                        'request_error',
                        1,
                        category='api',
                        tags={
                            'endpoint': request.endpoint or request.path,
                            'method': request.method,
                            'error_type': type(exception).__name__
                        }
                    )
    
    def _setup_compression(self):
        """Setup response compression middleware"""
        if self.config.enable_compression:
            try:
                compressor = ResponseCompressor(
                    threshold=self.config.compression_threshold,
                    level=self.config.compression_level
                )
                self.compression_middleware = CompressionMiddleware(self.app, compressor)
                logger.info("✅ Response compression enabled")
                
            except Exception as e:
                logger.error(f"❌ Failed to setup compression: {e}")
    
    def _register_performance_routes(self):
        """Register performance monitoring endpoints"""
        
        @self.app.route('/api/performance/status')
        def performance_status():
            """Get performance system status"""
            try:
                optimizer = get_performance_optimizer()
                monitor = get_performance_monitor()
                db_optimizer = get_database_optimizer()
                
                status = {
                    'timestamp': datetime.now().isoformat(),
                    'performance_optimizer': {
                        'initialized': optimizer is not None,
                        'components': list(optimizer.components.keys()) if optimizer else []
                    },
                    'performance_monitor': {
                        'initialized': monitor is not None,
                        'monitoring': monitor.is_monitoring if monitor else False
                    },
                    'database_optimizer': {
                        'initialized': db_optimizer is not None
                    },
                    'compression': {
                        'enabled': self.compression_middleware is not None
                    }
                }
                
                return jsonify({
                    'success': True,
                    'status': status
                })
                
            except Exception as e:
                logger.error(f"Error getting performance status: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/performance/metrics')
        def performance_metrics():
            """Get performance metrics"""
            try:
                optimizer = get_performance_optimizer()
                if not optimizer:
                    return jsonify({
                        'success': False,
                        'error': 'Performance optimizer not initialized'
                    }), 503
                
                metrics = optimizer.get_performance_metrics()
                
                return jsonify({
                    'success': True,
                    'metrics': metrics
                })
                
            except Exception as e:
                logger.error(f"Error getting performance metrics: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/performance/database')
        def database_performance():
            """Get database performance statistics"""
            try:
                db_optimizer = get_database_optimizer()
                if not db_optimizer:
                    return jsonify({
                        'success': False,
                        'error': 'Database optimizer not initialized'
                    }), 503
                
                stats = db_optimizer.get_performance_stats()
                
                return jsonify({
                    'success': True,
                    'database_performance': stats
                })
                
            except Exception as e:
                logger.error(f"Error getting database performance: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/performance/cache')
        def cache_performance():
            """Get cache performance statistics"""
            try:
                optimizer = get_performance_optimizer()
                if not optimizer or 'cache_manager' not in optimizer.components:
                    return jsonify({
                        'success': False,
                        'error': 'Cache manager not available'
                    }), 503
                
                cache_manager = optimizer.components['cache_manager']
                stats = cache_manager.get_stats()
                
                return jsonify({
                    'success': True,
                    'cache_performance': stats
                })
                
            except Exception as e:
                logger.error(f"Error getting cache performance: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/performance/compression')
        def compression_performance():
            """Get compression performance statistics"""
            try:
                if not self.compression_middleware:
                    return jsonify({
                        'success': False,
                        'error': 'Compression not enabled'
                    }), 503
                
                stats = self.compression_middleware.compressor.get_stats()
                
                return jsonify({
                    'success': True,
                    'compression_performance': stats
                })
                
            except Exception as e:
                logger.error(f"Error getting compression performance: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/performance/summary')
        def performance_summary():
            """Get comprehensive performance summary"""
            try:
                monitor = get_performance_monitor()
                if not monitor:
                    return jsonify({
                        'success': False,
                        'error': 'Performance monitor not initialized'
                    }), 503
                
                summary = monitor.get_performance_summary()
                
                return jsonify({
                    'success': True,
                    'performance_summary': summary
                })
                
            except Exception as e:
                logger.error(f"Error getting performance summary: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500


# Decorators for performance optimization
def cached_route(ttl: int = 3600):
    """
    Decorator for caching route responses
    
    Args:
        ttl: Time to live for cached responses in seconds
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            optimizer = get_performance_optimizer()
            if optimizer and 'cache_manager' in optimizer.components:
                cache_manager = optimizer.components['cache_manager']
                
                # Generate cache key
                cache_key = f"route:{request.endpoint}:{hash(str(request.args))}"
                
                # Try to get from cache
                cached_response = cache_manager.get(cache_key)
                if cached_response:
                    return cached_response
                
                # Execute function and cache result
                result = func(*args, **kwargs)
                cache_manager.set(cache_key, result, ttl)
                return result
            else:
                return func(*args, **kwargs)
        return wrapper
    return decorator


def timed_route(metric_name: Optional[str] = None):
    """
    Decorator for timing route execution
    
    Args:
        metric_name: Custom metric name (defaults to endpoint name)
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            if monitor:
                name = metric_name or request.endpoint or func.__name__
                with PerformanceTimer(monitor, f"route_{name}", "api"):
                    return func(*args, **kwargs)
            else:
                return func(*args, **kwargs)
        return wrapper
    return decorator


def optimized_route(cache_ttl: int = 3600, enable_timing: bool = True):
    """
    Decorator combining caching and timing for routes
    
    Args:
        cache_ttl: Cache time to live in seconds
        enable_timing: Whether to enable timing
    """
    def decorator(func):
        # Apply decorators in order
        if enable_timing:
            func = timed_route()(func)
        func = cached_route(cache_ttl)(func)
        return func
    return decorator


# Global integration instance
_flask_performance_integration = None


def init_performance_integration(app: Flask, config: Optional[PerformanceConfig] = None) -> bool:
    """
    Initialize Flask performance integration
    
    Args:
        app: Flask application
        config: Performance configuration
        
    Returns:
        True if initialization successful
    """
    global _flask_performance_integration
    
    try:
        _flask_performance_integration = FlaskPerformanceIntegration(app, config)
        logger.info("✅ Flask performance integration initialized")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize Flask performance integration: {e}")
        return False


def get_flask_performance_integration() -> Optional[FlaskPerformanceIntegration]:
    """Get the Flask performance integration instance"""
    return _flask_performance_integration
