"""
Performance Optimization Package for Budget Elasticity System

This package provides comprehensive performance optimization including:
- Redis caching for frequent predictions
- Database query optimization with indexing
- Asynchronous processing for heavy computations
- Client-side caching for static data
- API response compression and minification
- Memory usage optimization for ML models

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

from .optimization import PerformanceOptimizer
from .caching import CacheManager, RedisCache, MemoryCache
from .async_processing import AsyncTaskProcessor
from .monitoring import PerformanceMonitor
from .compression import ResponseCompressor
from .database_optimizer import DatabaseOptimizer

__all__ = [
    'PerformanceOptimizer',
    'CacheManager',
    'RedisCache',
    'MemoryCache',
    'AsyncTaskProcessor',
    'PerformanceMonitor',
    'ResponseCompressor',
    'DatabaseOptimizer'
]

__version__ = '1.0.0'
