#!/usr/bin/env python3
"""
Advanced Caching System for Budget Elasticity Performance Optimization

This module provides comprehensive caching solutions including:
- Redis caching for distributed caching
- Memory caching for fast local access
- Multi-tier caching with fallback mechanisms
- Cache statistics and monitoring
- Intelligent cache invalidation

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import time
import json
import pickle
import hashlib
from typing import Any, Optional, Dict, List, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from collections import OrderedDict
import threading

logger = logging.getLogger(__name__)

# Try to import Redis, fallback gracefully if not available
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logger.warning("Redis not available, using memory cache only")


@dataclass
class CacheStats:
    """Cache statistics tracking"""
    hits: int = 0
    misses: int = 0
    sets: int = 0
    deletes: int = 0
    evictions: int = 0
    errors: int = 0
    total_size: int = 0
    last_reset: datetime = field(default_factory=datetime.now)
    
    @property
    def hit_rate(self) -> float:
        """Calculate cache hit rate"""
        total = self.hits + self.misses
        return (self.hits / total * 100) if total > 0 else 0.0
    
    def reset(self):
        """Reset all statistics"""
        self.hits = 0
        self.misses = 0
        self.sets = 0
        self.deletes = 0
        self.evictions = 0
        self.errors = 0
        self.total_size = 0
        self.last_reset = datetime.now()


class CacheInterface(ABC):
    """Abstract base class for cache implementations"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        pass
    
    @abstractmethod
    def delete(self, key: str) -> bool:
        """Delete value from cache"""
        pass
    
    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        pass
    
    @abstractmethod
    def clear(self) -> bool:
        """Clear all cache entries"""
        pass
    
    @abstractmethod
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
        pass


class MemoryCache(CacheInterface):
    """
    High-performance in-memory cache with LRU eviction
    """
    
    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        """
        Initialize memory cache
        
        Args:
            max_size: Maximum number of items to store
            ttl: Default time to live in seconds
        """
        self.max_size = max_size
        self.default_ttl = ttl
        self.cache = OrderedDict()
        self.expiry_times = {}
        self.stats = CacheStats()
        self._lock = threading.RLock()
        
        logger.info(f"MemoryCache initialized with max_size={max_size}, ttl={ttl}")
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from memory cache"""
        with self._lock:
            try:
                # Check if key exists and not expired
                if key in self.cache:
                    if self._is_expired(key):
                        self._remove_expired(key)
                        self.stats.misses += 1
                        return None
                    
                    # Move to end (most recently used)
                    value = self.cache.pop(key)
                    self.cache[key] = value
                    self.stats.hits += 1
                    return value
                
                self.stats.misses += 1
                return None
                
            except Exception as e:
                logger.error(f"Error getting from memory cache: {e}")
                self.stats.errors += 1
                return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in memory cache"""
        with self._lock:
            try:
                # Calculate expiry time
                ttl = ttl or self.default_ttl
                expiry_time = datetime.now() + timedelta(seconds=ttl)
                
                # Remove expired entries if cache is full
                if len(self.cache) >= self.max_size:
                    self._cleanup_expired()
                    
                    # If still full, remove oldest entry
                    if len(self.cache) >= self.max_size:
                        oldest_key = next(iter(self.cache))
                        self._remove_key(oldest_key)
                        self.stats.evictions += 1
                
                # Add/update entry
                if key in self.cache:
                    self.cache.pop(key)  # Remove to update position
                
                self.cache[key] = value
                self.expiry_times[key] = expiry_time
                self.stats.sets += 1
                self.stats.total_size = len(self.cache)
                
                return True
                
            except Exception as e:
                logger.error(f"Error setting in memory cache: {e}")
                self.stats.errors += 1
                return False
    
    def delete(self, key: str) -> bool:
        """Delete value from memory cache"""
        with self._lock:
            try:
                if key in self.cache:
                    self._remove_key(key)
                    self.stats.deletes += 1
                    return True
                return False
                
            except Exception as e:
                logger.error(f"Error deleting from memory cache: {e}")
                self.stats.errors += 1
                return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists in memory cache"""
        with self._lock:
            if key in self.cache:
                if self._is_expired(key):
                    self._remove_expired(key)
                    return False
                return True
            return False
    
    def clear(self) -> bool:
        """Clear all entries from memory cache"""
        with self._lock:
            try:
                self.cache.clear()
                self.expiry_times.clear()
                self.stats.total_size = 0
                return True
                
            except Exception as e:
                logger.error(f"Error clearing memory cache: {e}")
                self.stats.errors += 1
                return False
    
    def get_stats(self) -> CacheStats:
        """Get memory cache statistics"""
        with self._lock:
            self.stats.total_size = len(self.cache)
            return self.stats
    
    def cleanup_expired(self):
        """Remove expired entries"""
        with self._lock:
            self._cleanup_expired()
    
    def _is_expired(self, key: str) -> bool:
        """Check if key is expired"""
        if key not in self.expiry_times:
            return True
        return datetime.now() > self.expiry_times[key]
    
    def _remove_expired(self, key: str):
        """Remove expired key"""
        self._remove_key(key)
    
    def _remove_key(self, key: str):
        """Remove key from cache and expiry times"""
        self.cache.pop(key, None)
        self.expiry_times.pop(key, None)
        self.stats.total_size = len(self.cache)
    
    def _cleanup_expired(self):
        """Remove all expired entries"""
        current_time = datetime.now()
        expired_keys = [
            key for key, expiry_time in self.expiry_times.items()
            if current_time > expiry_time
        ]
        
        for key in expired_keys:
            self._remove_key(key)


class RedisCache(CacheInterface):
    """
    Redis-based distributed cache
    """
    
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0, 
                 ttl: int = 3600, password: Optional[str] = None):
        """
        Initialize Redis cache
        
        Args:
            host: Redis server host
            port: Redis server port
            db: Redis database number
            ttl: Default time to live in seconds
            password: Redis password (optional)
        """
        if not REDIS_AVAILABLE:
            raise ImportError("Redis package not available")
        
        self.host = host
        self.port = port
        self.db = db
        self.default_ttl = ttl
        self.stats = CacheStats()
        
        try:
            self.client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=False,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
            
            # Test connection
            self.client.ping()
            logger.info(f"RedisCache connected to {host}:{port}/{db}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from Redis cache"""
        try:
            data = self.client.get(key)
            if data is not None:
                self.stats.hits += 1
                return pickle.loads(data)
            
            self.stats.misses += 1
            return None
            
        except Exception as e:
            logger.error(f"Error getting from Redis cache: {e}")
            self.stats.errors += 1
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in Redis cache"""
        try:
            ttl = ttl or self.default_ttl
            data = pickle.dumps(value)
            result = self.client.setex(key, ttl, data)
            
            if result:
                self.stats.sets += 1
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error setting in Redis cache: {e}")
            self.stats.errors += 1
            return False
    
    def delete(self, key: str) -> bool:
        """Delete value from Redis cache"""
        try:
            result = self.client.delete(key)
            if result > 0:
                self.stats.deletes += 1
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error deleting from Redis cache: {e}")
            self.stats.errors += 1
            return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists in Redis cache"""
        try:
            return bool(self.client.exists(key))
            
        except Exception as e:
            logger.error(f"Error checking existence in Redis cache: {e}")
            self.stats.errors += 1
            return False
    
    def clear(self) -> bool:
        """Clear all entries from Redis cache"""
        try:
            self.client.flushdb()
            return True
            
        except Exception as e:
            logger.error(f"Error clearing Redis cache: {e}")
            self.stats.errors += 1
            return False
    
    def get_stats(self) -> CacheStats:
        """Get Redis cache statistics"""
        try:
            info = self.client.info('memory')
            self.stats.total_size = info.get('used_memory', 0)
        except Exception as e:
            logger.error(f"Error getting Redis stats: {e}")
        
        return self.stats


class CacheManager:
    """
    Multi-tier cache manager with primary and fallback caches
    """
    
    def __init__(self, primary_cache: Optional[CacheInterface] = None, 
                 fallback_cache: Optional[CacheInterface] = None):
        """
        Initialize cache manager
        
        Args:
            primary_cache: Primary cache (e.g., Redis)
            fallback_cache: Fallback cache (e.g., Memory)
        """
        self.primary_cache = primary_cache
        self.fallback_cache = fallback_cache or MemoryCache()
        self.stats = CacheStats()
        
        logger.info("CacheManager initialized with multi-tier caching")
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache (try primary first, then fallback)"""
        # Try primary cache first
        if self.primary_cache:
            try:
                value = self.primary_cache.get(key)
                if value is not None:
                    self.stats.hits += 1
                    return value
            except Exception as e:
                logger.warning(f"Primary cache error: {e}")
        
        # Try fallback cache
        try:
            value = self.fallback_cache.get(key)
            if value is not None:
                self.stats.hits += 1
                # Populate primary cache if available
                if self.primary_cache:
                    try:
                        self.primary_cache.set(key, value)
                    except Exception:
                        pass  # Ignore primary cache errors
                return value
        except Exception as e:
            logger.error(f"Fallback cache error: {e}")
        
        self.stats.misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache (both primary and fallback)"""
        success = False
        
        # Set in primary cache
        if self.primary_cache:
            try:
                if self.primary_cache.set(key, value, ttl):
                    success = True
            except Exception as e:
                logger.warning(f"Primary cache set error: {e}")
        
        # Set in fallback cache
        try:
            if self.fallback_cache.set(key, value, ttl):
                success = True
        except Exception as e:
            logger.error(f"Fallback cache set error: {e}")
        
        if success:
            self.stats.sets += 1
        
        return success
    
    def delete(self, key: str) -> bool:
        """Delete value from cache (both primary and fallback)"""
        success = False
        
        # Delete from primary cache
        if self.primary_cache:
            try:
                if self.primary_cache.delete(key):
                    success = True
            except Exception as e:
                logger.warning(f"Primary cache delete error: {e}")
        
        # Delete from fallback cache
        try:
            if self.fallback_cache.delete(key):
                success = True
        except Exception as e:
            logger.error(f"Fallback cache delete error: {e}")
        
        if success:
            self.stats.deletes += 1
        
        return success
    
    def exists(self, key: str) -> bool:
        """Check if key exists in any cache"""
        # Check primary cache first
        if self.primary_cache:
            try:
                if self.primary_cache.exists(key):
                    return True
            except Exception as e:
                logger.warning(f"Primary cache exists error: {e}")
        
        # Check fallback cache
        try:
            return self.fallback_cache.exists(key)
        except Exception as e:
            logger.error(f"Fallback cache exists error: {e}")
            return False
    
    def clear(self) -> bool:
        """Clear all caches"""
        success = False
        
        # Clear primary cache
        if self.primary_cache:
            try:
                if self.primary_cache.clear():
                    success = True
            except Exception as e:
                logger.warning(f"Primary cache clear error: {e}")
        
        # Clear fallback cache
        try:
            if self.fallback_cache.clear():
                success = True
        except Exception as e:
            logger.error(f"Fallback cache clear error: {e}")
        
        return success
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        stats = {
            'manager_stats': {
                'hits': self.stats.hits,
                'misses': self.stats.misses,
                'hit_rate': self.stats.hit_rate,
                'sets': self.stats.sets,
                'deletes': self.stats.deletes
            }
        }
        
        if self.primary_cache:
            try:
                stats['primary_cache'] = self.primary_cache.get_stats().__dict__
            except Exception as e:
                logger.error(f"Error getting primary cache stats: {e}")
        
        try:
            stats['fallback_cache'] = self.fallback_cache.get_stats().__dict__
        except Exception as e:
            logger.error(f"Error getting fallback cache stats: {e}")
        
        return stats
    
    def cleanup_expired(self):
        """Clean up expired entries in all caches"""
        if self.primary_cache and hasattr(self.primary_cache, 'cleanup_expired'):
            try:
                self.primary_cache.cleanup_expired()
            except Exception as e:
                logger.warning(f"Primary cache cleanup error: {e}")
        
        if hasattr(self.fallback_cache, 'cleanup_expired'):
            try:
                self.fallback_cache.cleanup_expired()
            except Exception as e:
                logger.error(f"Fallback cache cleanup error: {e}")


def generate_cache_key(*args, **kwargs) -> str:
    """
    Generate a consistent cache key from arguments
    
    Args:
        *args: Positional arguments
        **kwargs: Keyword arguments
        
    Returns:
        Cache key string
    """
    key_data = {
        'args': args,
        'kwargs': sorted(kwargs.items()) if kwargs else {}
    }
    
    key_string = json.dumps(key_data, sort_keys=True, default=str)
    return hashlib.md5(key_string.encode()).hexdigest()
