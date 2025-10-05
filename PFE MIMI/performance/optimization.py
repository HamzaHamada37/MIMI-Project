#!/usr/bin/env python3
"""
Comprehensive Performance Optimization System for Budget Elasticity

This module provides the main performance optimization coordinator that manages:
- Redis caching for frequent predictions
- Database query optimization with indexing
- Asynchronous processing for heavy computations
- Client-side caching strategies
- API response compression and minification
- Memory usage optimization for ML models

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import time
import asyncio
import threading
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
import json
import gzip
import pickle
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import psutil
import gc

from .caching import CacheManager, RedisCache, MemoryCache
from .async_processing import AsyncTaskProcessor
from .monitoring import PerformanceMonitor, initialize_performance_monitor
from .compression import ResponseCompressor, initialize_compression
from .database_optimizer import DatabaseOptimizer, initialize_database_optimizer
from .monitoring import PerformanceMonitor
from .compression import ResponseCompressor
from .database_optimizer import DatabaseOptimizer

logger = logging.getLogger(__name__)


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""
    
    # Caching configuration
    enable_redis: bool = True
    redis_host: str = 'localhost'
    redis_port: int = 6379
    redis_db: int = 0
    cache_ttl: int = 3600  # 1 hour
    memory_cache_size: int = 1000
    
    # Async processing configuration
    max_workers: int = 4
    task_timeout: int = 300  # 5 minutes
    enable_background_processing: bool = True
    
    # Compression configuration
    enable_compression: bool = True
    compression_threshold: int = 1024  # bytes
    compression_level: int = 6
    
    # Database optimization
    enable_query_optimization: bool = True
    connection_pool_size: int = 20
    query_timeout: int = 30
    
    # Memory optimization
    enable_memory_optimization: bool = True
    gc_threshold: float = 0.8  # 80% memory usage
    model_cache_size: int = 5
    
    # Monitoring configuration
    enable_monitoring: bool = True
    metrics_retention_days: int = 7
    performance_log_level: str = 'INFO'


class PerformanceOptimizer:
    """
    Main performance optimization coordinator
    
    This class manages all performance optimization components and provides
    a unified interface for optimizing the budget elasticity system.
    """
    
    def __init__(self, config: Optional[PerformanceConfig] = None):
        """
        Initialize the performance optimizer
        
        Args:
            config: Performance optimization configuration
        """
        self.config = config or PerformanceConfig()
        self.is_initialized = False
        self.components = {}
        self.metrics = {}
        self.optimization_tasks = []
        
        # Thread pool for background tasks
        self.executor = ThreadPoolExecutor(max_workers=self.config.max_workers)
        
        logger.info("PerformanceOptimizer initialized")
    
    def initialize(self) -> bool:
        """
        Initialize all performance optimization components
        
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            logger.info("🚀 Initializing Performance Optimization System...")
            
            # Initialize cache manager
            self._initialize_cache_manager()
            
            # Initialize async processor
            self._initialize_async_processor()
            
            # Initialize performance monitor
            self._initialize_performance_monitor()
            
            # Initialize response compressor
            self._initialize_response_compressor()
            
            # Initialize database optimizer
            self._initialize_database_optimizer()
            
            # Start background optimization tasks
            self._start_background_tasks()
            
            self.is_initialized = True
            logger.info("✅ Performance Optimization System initialized successfully")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Performance Optimization System: {e}")
            return False
    
    def _initialize_cache_manager(self):
        """Initialize the cache manager with Redis and memory caching"""
        try:
            # Initialize Redis cache if enabled
            redis_cache = None
            if self.config.enable_redis:
                try:
                    redis_cache = RedisCache(
                        host=self.config.redis_host,
                        port=self.config.redis_port,
                        db=self.config.redis_db,
                        ttl=self.config.cache_ttl
                    )
                    logger.info("✅ Redis cache initialized")
                except Exception as e:
                    logger.warning(f"⚠️  Redis cache initialization failed: {e}")
                    redis_cache = None
            
            # Initialize memory cache as fallback
            memory_cache = MemoryCache(
                max_size=self.config.memory_cache_size,
                ttl=self.config.cache_ttl
            )
            
            # Create cache manager
            self.components['cache_manager'] = CacheManager(
                primary_cache=redis_cache,
                fallback_cache=memory_cache
            )
            
            logger.info("✅ Cache manager initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize cache manager: {e}")
            raise
    
    def _initialize_async_processor(self):
        """Initialize the async task processor"""
        try:
            self.components['async_processor'] = AsyncTaskProcessor(
                max_workers=self.config.max_workers,
                timeout=self.config.task_timeout
            )
            logger.info("✅ Async processor initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize async processor: {e}")
            raise
    
    def _initialize_performance_monitor(self):
        """Initialize the performance monitor"""
        try:
            if self.config.enable_monitoring:
                self.components['performance_monitor'] = PerformanceMonitor(
                    retention_days=self.config.metrics_retention_days
                )
                logger.info("✅ Performance monitor initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize performance monitor: {e}")
            raise
    
    def _initialize_response_compressor(self):
        """Initialize the response compressor"""
        try:
            if self.config.enable_compression:
                self.components['response_compressor'] = ResponseCompressor(
                    threshold=self.config.compression_threshold,
                    level=self.config.compression_level
                )
                logger.info("✅ Response compressor initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize response compressor: {e}")
            raise
    
    def _initialize_database_optimizer(self):
        """Initialize the database optimizer"""
        try:
            if self.config.enable_query_optimization:
                self.components['database_optimizer'] = DatabaseOptimizer(
                    pool_size=self.config.connection_pool_size,
                    timeout=self.config.query_timeout
                )
                logger.info("✅ Database optimizer initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize database optimizer: {e}")
            raise
    
    def _start_background_tasks(self):
        """Start background optimization tasks"""
        if self.config.enable_background_processing:
            # Memory cleanup task
            if self.config.enable_memory_optimization:
                self.optimization_tasks.append(
                    self.executor.submit(self._memory_cleanup_task)
                )
            
            # Cache cleanup task
            self.optimization_tasks.append(
                self.executor.submit(self._cache_cleanup_task)
            )
            
            # Performance monitoring task
            if self.config.enable_monitoring:
                self.optimization_tasks.append(
                    self.executor.submit(self._monitoring_task)
                )
            
            logger.info("✅ Background optimization tasks started")
    
    def optimize_prediction(self, prediction_func: Callable, *args, **kwargs) -> Any:
        """
        Optimize a prediction function call with caching and async processing
        
        Args:
            prediction_func: The prediction function to optimize
            *args: Arguments for the prediction function
            **kwargs: Keyword arguments for the prediction function
            
        Returns:
            Prediction result
        """
        if not self.is_initialized:
            logger.warning("Performance optimizer not initialized, running without optimization")
            return prediction_func(*args, **kwargs)
        
        start_time = time.time()
        
        try:
            # Generate cache key
            cache_key = self._generate_cache_key(prediction_func.__name__, args, kwargs)
            
            # Check cache first
            cache_manager = self.components.get('cache_manager')
            if cache_manager:
                cached_result = cache_manager.get(cache_key)
                if cached_result is not None:
                    self._record_metric('cache_hit', time.time() - start_time)
                    return cached_result
            
            # Execute prediction
            result = prediction_func(*args, **kwargs)
            
            # Cache the result
            if cache_manager:
                cache_manager.set(cache_key, result)
            
            execution_time = time.time() - start_time
            self._record_metric('prediction_time', execution_time)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in optimized prediction: {e}")
            # Fallback to direct execution
            return prediction_func(*args, **kwargs)
    
    def optimize_database_query(self, query_func: Callable, *args, **kwargs) -> Any:
        """
        Optimize a database query with caching and connection pooling
        
        Args:
            query_func: The database query function to optimize
            *args: Arguments for the query function
            **kwargs: Keyword arguments for the query function
            
        Returns:
            Query result
        """
        if not self.is_initialized:
            return query_func(*args, **kwargs)
        
        start_time = time.time()
        
        try:
            # Use database optimizer if available
            db_optimizer = self.components.get('database_optimizer')
            if db_optimizer:
                result = db_optimizer.execute_optimized_query(query_func, *args, **kwargs)
            else:
                result = query_func(*args, **kwargs)
            
            execution_time = time.time() - start_time
            self._record_metric('query_time', execution_time)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in optimized database query: {e}")
            return query_func(*args, **kwargs)
    
    def compress_response(self, data: Any, content_type: str = 'application/json') -> bytes:
        """
        Compress response data for efficient transmission
        
        Args:
            data: Data to compress
            content_type: Content type of the data
            
        Returns:
            Compressed data
        """
        compressor = self.components.get('response_compressor')
        if compressor:
            return compressor.compress(data, content_type)
        
        # Fallback to JSON encoding
        if isinstance(data, (dict, list)):
            return json.dumps(data).encode('utf-8')
        elif isinstance(data, str):
            return data.encode('utf-8')
        else:
            return str(data).encode('utf-8')
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics
        
        Returns:
            Dictionary of performance metrics
        """
        metrics = {
            'system_metrics': self._get_system_metrics(),
            'cache_metrics': self._get_cache_metrics(),
            'optimization_metrics': self.metrics.copy()
        }
        
        monitor = self.components.get('performance_monitor')
        if monitor:
            metrics['detailed_metrics'] = monitor.get_metrics()
        
        return metrics
    
    def _generate_cache_key(self, func_name: str, args: tuple, kwargs: dict) -> str:
        """Generate a cache key for function call"""
        key_data = {
            'function': func_name,
            'args': args,
            'kwargs': kwargs
        }
        return f"prediction:{hash(str(key_data))}"
    
    def _record_metric(self, metric_name: str, value: float):
        """Record a performance metric"""
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        
        self.metrics[metric_name].append({
            'value': value,
            'timestamp': datetime.now()
        })
        
        # Keep only recent metrics (last 1000 entries)
        if len(self.metrics[metric_name]) > 1000:
            self.metrics[metric_name] = self.metrics[metric_name][-1000:]
    
    def _get_system_metrics(self) -> Dict[str, Any]:
        """Get current system metrics"""
        import platform

        # Use appropriate disk path based on OS
        disk_path = 'C:' if platform.system() == 'Windows' else '/'

        try:
            disk = psutil.disk_usage(disk_path)
            disk_usage_percent = (disk.used / disk.total) * 100
        except Exception:
            # Fallback if disk access fails
            disk_usage_percent = 0.0

        return {
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage_percent': disk_usage_percent,
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_cache_metrics(self) -> Dict[str, Any]:
        """Get cache performance metrics"""
        cache_manager = self.components.get('cache_manager')
        if cache_manager:
            return cache_manager.get_stats()
        return {}
    
    def _memory_cleanup_task(self):
        """Background task for memory cleanup"""
        while True:
            try:
                memory_percent = psutil.virtual_memory().percent
                if memory_percent > self.config.gc_threshold * 100:
                    logger.info(f"Memory usage high ({memory_percent:.1f}%), running garbage collection")
                    gc.collect()
                
                time.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in memory cleanup task: {e}")
                time.sleep(60)
    
    def _cache_cleanup_task(self):
        """Background task for cache cleanup"""
        while True:
            try:
                cache_manager = self.components.get('cache_manager')
                if cache_manager:
                    cache_manager.cleanup_expired()
                
                time.sleep(300)  # Cleanup every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in cache cleanup task: {e}")
                time.sleep(300)
    
    def _monitoring_task(self):
        """Background task for performance monitoring"""
        while True:
            try:
                monitor = self.components.get('performance_monitor')
                if monitor:
                    system_metrics = self._get_system_metrics()
                    monitor.record_system_metrics(system_metrics)
                
                time.sleep(30)  # Record metrics every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in monitoring task: {e}")
                time.sleep(30)
    
    def shutdown(self):
        """Shutdown the performance optimizer and cleanup resources"""
        logger.info("Shutting down Performance Optimization System...")
        
        # Cancel background tasks
        for task in self.optimization_tasks:
            task.cancel()
        
        # Shutdown executor
        self.executor.shutdown(wait=True)
        
        # Cleanup components
        for component_name, component in self.components.items():
            if hasattr(component, 'shutdown'):
                try:
                    component.shutdown()
                    logger.info(f"✅ {component_name} shutdown complete")
                except Exception as e:
                    logger.error(f"❌ Error shutting down {component_name}: {e}")
        
        self.is_initialized = False
        logger.info("✅ Performance Optimization System shutdown complete")


# Global performance optimizer instance
_performance_optimizer = None


def initialize_performance_optimizer(config: Optional[PerformanceConfig] = None) -> bool:
    """
    Initialize the global performance optimizer
    
    Args:
        config: Performance optimization configuration
        
    Returns:
        True if initialization successful, False otherwise
    """
    global _performance_optimizer
    
    try:
        _performance_optimizer = PerformanceOptimizer(config)
        return _performance_optimizer.initialize()
    except Exception as e:
        logger.error(f"Failed to initialize performance optimizer: {e}")
        return False


def get_performance_optimizer() -> Optional[PerformanceOptimizer]:
    """
    Get the global performance optimizer instance
    
    Returns:
        PerformanceOptimizer instance or None if not initialized
    """
    return _performance_optimizer


def optimize_prediction(prediction_func: Callable, *args, **kwargs) -> Any:
    """
    Optimize a prediction function call (convenience function)
    
    Args:
        prediction_func: The prediction function to optimize
        *args: Arguments for the prediction function
        **kwargs: Keyword arguments for the prediction function
        
    Returns:
        Prediction result
    """
    optimizer = get_performance_optimizer()
    if optimizer:
        return optimizer.optimize_prediction(prediction_func, *args, **kwargs)
    else:
        return prediction_func(*args, **kwargs)


def optimize_database_query(query_func: Callable, *args, **kwargs) -> Any:
    """
    Optimize a database query (convenience function)

    Args:
        query_func: The database query function to optimize
        *args: Arguments for the query function
        **kwargs: Keyword arguments for the query function

    Returns:
        Query result
    """
    optimizer = get_performance_optimizer()
    if optimizer:
        return optimizer.optimize_database_query(query_func, *args, **kwargs)
    else:
        return query_func(*args, **kwargs)


# Performance decorators for easy integration
def cached_prediction(ttl: int = 3600):
    """
    Decorator for caching prediction results

    Args:
        ttl: Time to live for cached results in seconds
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            return optimize_prediction(func, *args, **kwargs)
        return wrapper
    return decorator


def optimized_query(timeout: int = 30):
    """
    Decorator for optimizing database queries

    Args:
        timeout: Query timeout in seconds
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            return optimize_database_query(func, *args, **kwargs)
        return wrapper
    return decorator
