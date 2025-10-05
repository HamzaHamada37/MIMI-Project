#!/usr/bin/env python3
"""
Database Performance Optimization System for Budget Elasticity

This module provides comprehensive database optimization including:
- Connection pooling for efficient database access
- Query optimization and caching
- Index management and recommendations
- Query performance monitoring
- Database maintenance and cleanup

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import sqlite3
import threading
import time
from typing import Any, Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from contextlib import contextmanager
import queue
import hashlib
import json
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class QueryStats:
    """Query performance statistics"""
    query_hash: str
    query_text: str
    execution_count: int = 0
    total_time: float = 0.0
    min_time: float = float('inf')
    max_time: float = 0.0
    avg_time: float = 0.0
    last_executed: Optional[datetime] = None
    
    def update(self, execution_time: float):
        """Update statistics with new execution"""
        self.execution_count += 1
        self.total_time += execution_time
        self.min_time = min(self.min_time, execution_time)
        self.max_time = max(self.max_time, execution_time)
        self.avg_time = self.total_time / self.execution_count
        self.last_executed = datetime.now()


@dataclass
class ConnectionStats:
    """Connection pool statistics"""
    total_connections: int = 0
    active_connections: int = 0
    idle_connections: int = 0
    connections_created: int = 0
    connections_closed: int = 0
    connection_errors: int = 0
    total_queries: int = 0
    total_query_time: float = 0.0
    
    @property
    def avg_query_time(self) -> float:
        return self.total_query_time / max(self.total_queries, 1)


class DatabaseConnection:
    """Enhanced database connection with monitoring"""
    
    def __init__(self, db_path: str, timeout: int = 30):
        self.db_path = db_path
        self.timeout = timeout
        self.connection = None
        self.created_at = datetime.now()
        self.last_used = datetime.now()
        self.query_count = 0
        self.is_active = False
        self._lock = threading.Lock()
    
    def connect(self):
        """Establish database connection"""
        if self.connection is None:
            self.connection = sqlite3.connect(
                self.db_path,
                timeout=self.timeout,
                check_same_thread=False
            )
            self.connection.row_factory = sqlite3.Row
            # Enable WAL mode for better concurrency
            self.connection.execute("PRAGMA journal_mode=WAL")
            self.connection.execute("PRAGMA synchronous=NORMAL")
            self.connection.execute("PRAGMA cache_size=10000")
            self.connection.execute("PRAGMA temp_store=MEMORY")
    
    def execute(self, query: str, params: Optional[tuple] = None) -> sqlite3.Cursor:
        """Execute query with monitoring"""
        with self._lock:
            self.connect()
            self.is_active = True
            self.last_used = datetime.now()
            self.query_count += 1
            
            try:
                if params:
                    cursor = self.connection.execute(query, params)
                else:
                    cursor = self.connection.execute(query)
                return cursor
            finally:
                self.is_active = False
    
    def close(self):
        """Close database connection"""
        with self._lock:
            if self.connection:
                self.connection.close()
                self.connection = None
    
    def is_expired(self, max_idle_time: int = 300) -> bool:
        """Check if connection is expired"""
        idle_time = (datetime.now() - self.last_used).total_seconds()
        return idle_time > max_idle_time


class ConnectionPool:
    """Database connection pool with automatic management"""
    
    def __init__(self, db_path: str, pool_size: int = 20, timeout: int = 30):
        self.db_path = db_path
        self.pool_size = pool_size
        self.timeout = timeout
        
        # Connection management
        self.available_connections = queue.Queue(maxsize=pool_size)
        self.all_connections: List[DatabaseConnection] = []
        self.stats = ConnectionStats()
        
        # Thread safety
        self._lock = threading.RLock()
        
        # Initialize pool
        self._initialize_pool()
        
        # Start maintenance thread
        self.maintenance_thread = threading.Thread(target=self._maintenance_loop, daemon=True)
        self.maintenance_thread.start()
        
        logger.info(f"Connection pool initialized with {pool_size} connections")
    
    def _initialize_pool(self):
        """Initialize connection pool"""
        for _ in range(self.pool_size):
            conn = DatabaseConnection(self.db_path, self.timeout)
            self.all_connections.append(conn)
            self.available_connections.put(conn)
            self.stats.connections_created += 1
        
        self.stats.total_connections = len(self.all_connections)
    
    @contextmanager
    def get_connection(self):
        """Get connection from pool (context manager)"""
        connection = None
        try:
            # Get connection from pool
            try:
                connection = self.available_connections.get(timeout=5)
                self.stats.active_connections += 1
                self.stats.idle_connections = self.available_connections.qsize()
                yield connection
            except queue.Empty:
                logger.warning("Connection pool exhausted, creating temporary connection")
                connection = DatabaseConnection(self.db_path, self.timeout)
                self.stats.connection_errors += 1
                yield connection
                
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            self.stats.connection_errors += 1
            raise
        finally:
            # Return connection to pool
            if connection and connection in self.all_connections:
                self.available_connections.put(connection)
                self.stats.active_connections -= 1
                self.stats.idle_connections = self.available_connections.qsize()
            elif connection:
                # Close temporary connection
                connection.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[sqlite3.Row]:
        """Execute query using connection pool"""
        start_time = time.time()
        
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                results = cursor.fetchall()
                
                # Update statistics
                execution_time = time.time() - start_time
                self.stats.total_queries += 1
                self.stats.total_query_time += execution_time
                
                return results
                
        except Exception as e:
            logger.error(f"Query execution error: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get connection pool statistics"""
        with self._lock:
            return {
                'total_connections': self.stats.total_connections,
                'active_connections': self.stats.active_connections,
                'idle_connections': self.stats.idle_connections,
                'connections_created': self.stats.connections_created,
                'connections_closed': self.stats.connections_closed,
                'connection_errors': self.stats.connection_errors,
                'total_queries': self.stats.total_queries,
                'total_query_time': self.stats.total_query_time,
                'avg_query_time': self.stats.avg_query_time,
                'pool_size': self.pool_size
            }
    
    def _maintenance_loop(self):
        """Background maintenance for connection pool"""
        while True:
            try:
                time.sleep(60)  # Run every minute
                self._cleanup_expired_connections()
            except Exception as e:
                logger.error(f"Connection pool maintenance error: {e}")
    
    def _cleanup_expired_connections(self):
        """Clean up expired connections"""
        with self._lock:
            expired_connections = []
            
            # Check all connections for expiration
            for conn in self.all_connections:
                if conn.is_expired():
                    expired_connections.append(conn)
            
            # Replace expired connections
            for expired_conn in expired_connections:
                try:
                    expired_conn.close()
                    self.all_connections.remove(expired_conn)
                    
                    # Create new connection
                    new_conn = DatabaseConnection(self.db_path, self.timeout)
                    self.all_connections.append(new_conn)
                    self.available_connections.put(new_conn)
                    
                    self.stats.connections_closed += 1
                    self.stats.connections_created += 1
                    
                except Exception as e:
                    logger.error(f"Error replacing expired connection: {e}")
    
    def close_all(self):
        """Close all connections in pool"""
        with self._lock:
            for conn in self.all_connections:
                try:
                    conn.close()
                except Exception as e:
                    logger.error(f"Error closing connection: {e}")
            
            self.all_connections.clear()
            
            # Clear queue
            while not self.available_connections.empty():
                try:
                    self.available_connections.get_nowait()
                except queue.Empty:
                    break


class QueryOptimizer:
    """Query optimization and caching system"""
    
    def __init__(self, cache_size: int = 1000):
        self.cache_size = cache_size
        self.query_cache: Dict[str, Any] = {}
        self.query_stats: Dict[str, QueryStats] = {}
        self.cache_hits = 0
        self.cache_misses = 0
        self._lock = threading.RLock()
    
    def get_query_hash(self, query: str, params: Optional[tuple] = None) -> str:
        """Generate hash for query and parameters"""
        query_data = f"{query}:{params}" if params else query
        return hashlib.md5(query_data.encode()).hexdigest()
    
    def execute_cached_query(self, connection_pool: ConnectionPool, 
                           query: str, params: Optional[tuple] = None,
                           cache_ttl: int = 300) -> List[sqlite3.Row]:
        """Execute query with caching"""
        query_hash = self.get_query_hash(query, params)
        
        with self._lock:
            # Check cache first
            if query_hash in self.query_cache:
                cached_data = self.query_cache[query_hash]
                cache_time = cached_data.get('timestamp', datetime.min)
                
                if datetime.now() - cache_time < timedelta(seconds=cache_ttl):
                    self.cache_hits += 1
                    return cached_data['results']
                else:
                    # Remove expired cache entry
                    del self.query_cache[query_hash]
            
            # Execute query
            start_time = time.time()
            results = connection_pool.execute_query(query, params)
            execution_time = time.time() - start_time
            
            # Update query statistics
            if query_hash not in self.query_stats:
                self.query_stats[query_hash] = QueryStats(
                    query_hash=query_hash,
                    query_text=query[:200] + "..." if len(query) > 200 else query
                )
            
            self.query_stats[query_hash].update(execution_time)
            
            # Cache results if beneficial
            if self._should_cache_query(query, execution_time):
                self.query_cache[query_hash] = {
                    'results': results,
                    'timestamp': datetime.now()
                }
                
                # Limit cache size
                if len(self.query_cache) > self.cache_size:
                    # Remove oldest entries
                    oldest_keys = sorted(
                        self.query_cache.keys(),
                        key=lambda k: self.query_cache[k]['timestamp']
                    )[:len(self.query_cache) - self.cache_size + 1]
                    
                    for key in oldest_keys:
                        del self.query_cache[key]
            
            self.cache_misses += 1
            return results
    
    def _should_cache_query(self, query: str, execution_time: float) -> bool:
        """Determine if query should be cached"""
        # Cache SELECT queries that take more than 100ms
        if query.strip().upper().startswith('SELECT') and execution_time > 0.1:
            return True
        
        # Don't cache INSERT, UPDATE, DELETE queries
        if any(query.strip().upper().startswith(cmd) for cmd in ['INSERT', 'UPDATE', 'DELETE']):
            return False
        
        return False
    
    def get_query_stats(self) -> List[Dict[str, Any]]:
        """Get query performance statistics"""
        with self._lock:
            return [
                {
                    'query_hash': stats.query_hash,
                    'query_text': stats.query_text,
                    'execution_count': stats.execution_count,
                    'avg_time': stats.avg_time,
                    'min_time': stats.min_time,
                    'max_time': stats.max_time,
                    'total_time': stats.total_time,
                    'last_executed': stats.last_executed.isoformat() if stats.last_executed else None
                }
                for stats in sorted(self.query_stats.values(), key=lambda x: x.avg_time, reverse=True)
            ]
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            total_requests = self.cache_hits + self.cache_misses
            hit_rate = (self.cache_hits / total_requests * 100) if total_requests > 0 else 0
            
            return {
                'cache_size': len(self.query_cache),
                'max_cache_size': self.cache_size,
                'cache_hits': self.cache_hits,
                'cache_misses': self.cache_misses,
                'hit_rate': hit_rate,
                'total_queries_tracked': len(self.query_stats)
            }
    
    def clear_cache(self):
        """Clear query cache"""
        with self._lock:
            self.query_cache.clear()
            logger.info("Query cache cleared")


class DatabaseOptimizer:
    """
    Main database optimization coordinator
    """
    
    def __init__(self, pool_size: int = 20, timeout: int = 30, 
                 cache_size: int = 1000, db_path: str = "database/budget_elasticity.db"):
        """
        Initialize database optimizer
        
        Args:
            pool_size: Connection pool size
            timeout: Query timeout in seconds
            cache_size: Query cache size
            db_path: Database file path
        """
        self.db_path = db_path
        self.pool_size = pool_size
        self.timeout = timeout
        
        # Initialize components
        self.connection_pool = ConnectionPool(db_path, pool_size, timeout)
        self.query_optimizer = QueryOptimizer(cache_size)
        
        # Performance tracking
        self.optimization_stats = {
            'queries_optimized': 0,
            'total_time_saved': 0.0,
            'indexes_created': 0,
            'maintenance_runs': 0
        }
        
        logger.info("DatabaseOptimizer initialized")
    
    def execute_optimized_query(self, query_func: Callable, *args, **kwargs) -> Any:
        """Execute query with optimization"""
        # If it's a direct SQL query
        if isinstance(query_func, str):
            return self.query_optimizer.execute_cached_query(
                self.connection_pool, 
                query_func, 
                args[0] if args else None
            )
        
        # If it's a function that executes queries
        start_time = time.time()
        result = query_func(*args, **kwargs)
        execution_time = time.time() - start_time
        
        self.optimization_stats['queries_optimized'] += 1
        
        return result
    
    def create_indexes(self, table_indexes: Dict[str, List[str]]):
        """Create database indexes for performance"""
        try:
            with self.connection_pool.get_connection() as conn:
                for table, columns in table_indexes.items():
                    for column in columns:
                        index_name = f"idx_{table}_{column}"
                        create_index_sql = f"CREATE INDEX IF NOT EXISTS {index_name} ON {table}({column})"
                        
                        try:
                            conn.execute(create_index_sql)
                            self.optimization_stats['indexes_created'] += 1
                            logger.info(f"Created index: {index_name}")
                        except Exception as e:
                            logger.warning(f"Failed to create index {index_name}: {e}")
            
            logger.info(f"Index creation complete: {self.optimization_stats['indexes_created']} indexes created")
            
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
    
    def analyze_database(self) -> Dict[str, Any]:
        """Analyze database for optimization opportunities"""
        analysis = {
            'table_stats': {},
            'index_recommendations': [],
            'slow_queries': [],
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            with self.connection_pool.get_connection() as conn:
                # Get table statistics
                tables_cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [row[0] for row in tables_cursor.fetchall()]
                
                for table in tables:
                    try:
                        # Get row count
                        count_cursor = conn.execute(f"SELECT COUNT(*) FROM {table}")
                        row_count = count_cursor.fetchone()[0]
                        
                        # Get table info
                        info_cursor = conn.execute(f"PRAGMA table_info({table})")
                        columns = [row[1] for row in info_cursor.fetchall()]
                        
                        analysis['table_stats'][table] = {
                            'row_count': row_count,
                            'columns': columns
                        }
                        
                        # Recommend indexes for large tables
                        if row_count > 1000:
                            analysis['index_recommendations'].append({
                                'table': table,
                                'reason': f'Large table with {row_count} rows',
                                'suggested_columns': [col for col in columns if col.endswith('_id') or col == 'id']
                            })
                            
                    except Exception as e:
                        logger.warning(f"Error analyzing table {table}: {e}")
                
                # Get slow queries from optimizer
                slow_queries = [
                    query for query in self.query_optimizer.get_query_stats()
                    if query['avg_time'] > 0.5  # Queries taking more than 500ms
                ]
                analysis['slow_queries'] = slow_queries[:10]  # Top 10 slow queries
            
        except Exception as e:
            logger.error(f"Database analysis error: {e}")
            analysis['error'] = str(e)
        
        return analysis
    
    def run_maintenance(self):
        """Run database maintenance tasks"""
        try:
            with self.connection_pool.get_connection() as conn:
                # Vacuum database
                conn.execute("VACUUM")
                
                # Analyze database for query planner
                conn.execute("ANALYZE")
                
                # Update statistics
                conn.execute("PRAGMA optimize")
                
            self.optimization_stats['maintenance_runs'] += 1
            logger.info("Database maintenance completed")
            
        except Exception as e:
            logger.error(f"Database maintenance error: {e}")
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get comprehensive performance statistics"""
        return {
            'connection_pool': self.connection_pool.get_stats(),
            'query_cache': self.query_optimizer.get_cache_stats(),
            'optimization': self.optimization_stats,
            'slow_queries': self.query_optimizer.get_query_stats()[:5],  # Top 5 slow queries
            'timestamp': datetime.now().isoformat()
        }
    
    def shutdown(self):
        """Shutdown database optimizer"""
        try:
            self.connection_pool.close_all()
            logger.info("DatabaseOptimizer shutdown complete")
        except Exception as e:
            logger.error(f"Error during DatabaseOptimizer shutdown: {e}")


# Global database optimizer instance
_database_optimizer = None


def initialize_database_optimizer(pool_size: int = 20, timeout: int = 30,
                                cache_size: int = 1000, 
                                db_path: str = "database/budget_elasticity.db") -> bool:
    """Initialize global database optimizer"""
    global _database_optimizer
    
    try:
        _database_optimizer = DatabaseOptimizer(
            pool_size=pool_size,
            timeout=timeout,
            cache_size=cache_size,
            db_path=db_path
        )
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database optimizer: {e}")
        return False


def get_database_optimizer() -> Optional[DatabaseOptimizer]:
    """Get global database optimizer instance"""
    return _database_optimizer


def optimized_query(query_func: Callable, *args, **kwargs) -> Any:
    """Execute optimized query (convenience function)"""
    optimizer = get_database_optimizer()
    if optimizer:
        return optimizer.execute_optimized_query(query_func, *args, **kwargs)
    else:
        return query_func(*args, **kwargs)
