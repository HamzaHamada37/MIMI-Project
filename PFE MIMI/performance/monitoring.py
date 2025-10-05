#!/usr/bin/env python3
"""
Performance Monitoring System for Budget Elasticity Optimization

This module provides comprehensive performance monitoring including:
- Real-time system metrics collection
- API response time tracking
- Database query performance monitoring
- Memory and CPU usage tracking
- Performance alerts and notifications
- Historical performance analysis

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import time
import threading
import psutil
import gc
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import deque, defaultdict
import json
import sqlite3
from pathlib import Path
import statistics

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetric:
    """Individual performance metric"""
    name: str
    value: float
    timestamp: datetime
    category: str = "general"
    tags: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'value': self.value,
            'timestamp': self.timestamp.isoformat(),
            'category': self.category,
            'tags': self.tags
        }


@dataclass
class SystemMetrics:
    """System-level performance metrics"""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_usage_percent: float
    disk_free_gb: float
    network_bytes_sent: int
    network_bytes_recv: int
    process_count: int
    thread_count: int
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'cpu_percent': self.cpu_percent,
            'memory_percent': self.memory_percent,
            'memory_used_mb': self.memory_used_mb,
            'memory_available_mb': self.memory_available_mb,
            'disk_usage_percent': self.disk_usage_percent,
            'disk_free_gb': self.disk_free_gb,
            'network_bytes_sent': self.network_bytes_sent,
            'network_bytes_recv': self.network_bytes_recv,
            'process_count': self.process_count,
            'thread_count': self.thread_count,
            'timestamp': self.timestamp.isoformat()
        }


class PerformanceAlert:
    """Performance alert configuration and tracking"""
    
    def __init__(self, name: str, condition: Callable[[float], bool], 
                 message: str, cooldown_minutes: int = 5):
        self.name = name
        self.condition = condition
        self.message = message
        self.cooldown_minutes = cooldown_minutes
        self.last_triggered = None
        self.trigger_count = 0
    
    def check_and_trigger(self, value: float) -> bool:
        """Check condition and trigger alert if necessary"""
        if not self.condition(value):
            return False
        
        # Check cooldown
        if self.last_triggered:
            time_since_last = datetime.now() - self.last_triggered
            if time_since_last < timedelta(minutes=self.cooldown_minutes):
                return False
        
        # Trigger alert
        self.last_triggered = datetime.now()
        self.trigger_count += 1
        logger.warning(f"PERFORMANCE ALERT: {self.message} (Value: {value})")
        return True


class PerformanceMonitor:
    """
    Comprehensive performance monitoring system
    """
    
    def __init__(self, retention_days: int = 7, db_path: Optional[str] = None):
        """
        Initialize performance monitor
        
        Args:
            retention_days: Days to retain performance data
            db_path: Path to SQLite database for persistent storage
        """
        self.retention_days = retention_days
        self.db_path = db_path or "performance/performance_metrics.db"
        
        # In-memory metrics storage
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=10000))
        self.system_metrics: deque = deque(maxlen=1000)
        
        # Performance tracking
        self.request_times: deque = deque(maxlen=1000)
        self.query_times: deque = deque(maxlen=1000)
        self.prediction_times: deque = deque(maxlen=1000)
        
        # Alerts
        self.alerts: List[PerformanceAlert] = []
        self._setup_default_alerts()
        
        # Monitoring control
        self.is_monitoring = False
        self.monitor_thread = None
        self.monitor_interval = 30  # seconds
        
        # Database setup
        self._setup_database()
        
        logger.info("PerformanceMonitor initialized")
    
    def start_monitoring(self):
        """Start continuous performance monitoring"""
        if self.is_monitoring:
            logger.warning("Performance monitoring is already running")
            return
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("Performance monitoring started")
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        if not self.is_monitoring:
            return
        
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        
        logger.info("Performance monitoring stopped")
    
    def record_metric(self, name: str, value: float, category: str = "general", 
                     tags: Optional[Dict[str, str]] = None):
        """
        Record a performance metric
        
        Args:
            name: Metric name
            value: Metric value
            category: Metric category
            tags: Additional tags for the metric
        """
        metric = PerformanceMetric(
            name=name,
            value=value,
            timestamp=datetime.now(),
            category=category,
            tags=tags or {}
        )
        
        # Store in memory
        self.metrics[name].append(metric)
        
        # Store in database
        self._store_metric_to_db(metric)
        
        # Check alerts
        self._check_alerts(name, value)
    
    def record_request_time(self, duration: float, endpoint: str = ""):
        """Record API request time"""
        self.request_times.append(duration)
        self.record_metric(
            f"request_time_{endpoint}" if endpoint else "request_time",
            duration,
            category="api",
            tags={"endpoint": endpoint}
        )
    
    def record_query_time(self, duration: float, query_type: str = ""):
        """Record database query time"""
        self.query_times.append(duration)
        self.record_metric(
            f"query_time_{query_type}" if query_type else "query_time",
            duration,
            category="database",
            tags={"query_type": query_type}
        )
    
    def record_prediction_time(self, duration: float, model_name: str = ""):
        """Record ML prediction time"""
        self.prediction_times.append(duration)
        self.record_metric(
            f"prediction_time_{model_name}" if model_name else "prediction_time",
            duration,
            category="ml",
            tags={"model": model_name}
        )
    
    def record_system_metrics(self, metrics: Optional[Dict[str, Any]] = None):
        """Record system performance metrics"""
        if metrics is None:
            metrics = self._collect_system_metrics()
        
        system_metric = SystemMetrics(**metrics)
        self.system_metrics.append(system_metric)
        
        # Record individual metrics
        for key, value in metrics.items():
            if isinstance(value, (int, float)):
                self.record_metric(f"system_{key}", value, category="system")
    
    def get_metrics(self, name: Optional[str] = None, 
                   category: Optional[str] = None,
                   hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get performance metrics
        
        Args:
            name: Specific metric name (optional)
            category: Metric category filter (optional)
            hours: Hours of data to retrieve
            
        Returns:
            List of metric dictionaries
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        results = []
        
        if name:
            # Get specific metric
            if name in self.metrics:
                for metric in self.metrics[name]:
                    if metric.timestamp >= cutoff_time:
                        if not category or metric.category == category:
                            results.append(metric.to_dict())
        else:
            # Get all metrics
            for metric_name, metric_list in self.metrics.items():
                for metric in metric_list:
                    if metric.timestamp >= cutoff_time:
                        if not category or metric.category == category:
                            results.append(metric.to_dict())
        
        return sorted(results, key=lambda x: x['timestamp'])
    
    def get_system_metrics(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get system metrics for specified hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [
            metric.to_dict() for metric in self.system_metrics
            if metric.timestamp >= cutoff_time
        ]
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary statistics"""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'monitoring_status': self.is_monitoring,
            'metrics_count': sum(len(metrics) for metrics in self.metrics.values()),
            'system_metrics_count': len(self.system_metrics),
            'alerts_triggered': sum(alert.trigger_count for alert in self.alerts)
        }
        
        # Request time statistics
        if self.request_times:
            summary['request_times'] = {
                'count': len(self.request_times),
                'avg': statistics.mean(self.request_times),
                'median': statistics.median(self.request_times),
                'min': min(self.request_times),
                'max': max(self.request_times),
                'p95': statistics.quantiles(self.request_times, n=20)[18] if len(self.request_times) > 20 else max(self.request_times)
            }
        
        # Query time statistics
        if self.query_times:
            summary['query_times'] = {
                'count': len(self.query_times),
                'avg': statistics.mean(self.query_times),
                'median': statistics.median(self.query_times),
                'min': min(self.query_times),
                'max': max(self.query_times),
                'p95': statistics.quantiles(self.query_times, n=20)[18] if len(self.query_times) > 20 else max(self.query_times)
            }
        
        # Prediction time statistics
        if self.prediction_times:
            summary['prediction_times'] = {
                'count': len(self.prediction_times),
                'avg': statistics.mean(self.prediction_times),
                'median': statistics.median(self.prediction_times),
                'min': min(self.prediction_times),
                'max': max(self.prediction_times),
                'p95': statistics.quantiles(self.prediction_times, n=20)[18] if len(self.prediction_times) > 20 else max(self.prediction_times)
            }
        
        # Current system metrics
        if self.system_metrics:
            latest_system = self.system_metrics[-1]
            summary['current_system'] = latest_system.to_dict()
        
        return summary
    
    def add_alert(self, name: str, condition: Callable[[float], bool], 
                  message: str, cooldown_minutes: int = 5):
        """Add a performance alert"""
        alert = PerformanceAlert(name, condition, message, cooldown_minutes)
        self.alerts.append(alert)
        logger.info(f"Added performance alert: {name}")
    
    def cleanup_old_data(self):
        """Clean up old performance data"""
        cutoff_time = datetime.now() - timedelta(days=self.retention_days)
        
        # Clean up in-memory metrics
        for metric_name in list(self.metrics.keys()):
            metric_list = self.metrics[metric_name]
            # Convert to list, filter, and convert back to deque
            filtered_metrics = [m for m in metric_list if m.timestamp >= cutoff_time]
            self.metrics[metric_name] = deque(filtered_metrics, maxlen=metric_list.maxlen)
        
        # Clean up system metrics
        filtered_system = [m for m in self.system_metrics if m.timestamp >= cutoff_time]
        self.system_metrics = deque(filtered_system, maxlen=self.system_metrics.maxlen)
        
        # Clean up database
        self._cleanup_database(cutoff_time)
        
        logger.info(f"Cleaned up performance data older than {self.retention_days} days")
    
    def _setup_default_alerts(self):
        """Setup default performance alerts"""
        # High CPU usage
        self.add_alert(
            "high_cpu",
            lambda x: x > 80,
            "High CPU usage detected",
            cooldown_minutes=5
        )
        
        # High memory usage
        self.add_alert(
            "high_memory",
            lambda x: x > 85,
            "High memory usage detected",
            cooldown_minutes=5
        )
        
        # Slow API requests
        self.add_alert(
            "slow_request",
            lambda x: x > 2.0,
            "Slow API request detected",
            cooldown_minutes=1
        )
        
        # Slow database queries
        self.add_alert(
            "slow_query",
            lambda x: x > 1.0,
            "Slow database query detected",
            cooldown_minutes=1
        )
        
        # Slow predictions
        self.add_alert(
            "slow_prediction",
            lambda x: x > 0.5,
            "Slow ML prediction detected",
            cooldown_minutes=1
        )
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """Collect current system metrics"""
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory metrics
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_used_mb = memory.used / (1024 * 1024)
        memory_available_mb = memory.available / (1024 * 1024)
        
        # Disk metrics
        import platform
        disk_path = 'C:' if platform.system() == 'Windows' else '/'

        try:
            disk = psutil.disk_usage(disk_path)
            disk_usage_percent = (disk.used / disk.total) * 100
            disk_free_gb = disk.free / (1024 * 1024 * 1024)
        except Exception:
            # Fallback if disk access fails
            disk_usage_percent = 0.0
            disk_free_gb = 0.0
        
        # Network metrics
        network = psutil.net_io_counters()
        network_bytes_sent = network.bytes_sent
        network_bytes_recv = network.bytes_recv
        
        # Process metrics
        process_count = len(psutil.pids())
        thread_count = threading.active_count()
        
        return {
            'cpu_percent': cpu_percent,
            'memory_percent': memory_percent,
            'memory_used_mb': memory_used_mb,
            'memory_available_mb': memory_available_mb,
            'disk_usage_percent': disk_usage_percent,
            'disk_free_gb': disk_free_gb,
            'network_bytes_sent': network_bytes_sent,
            'network_bytes_recv': network_bytes_recv,
            'process_count': process_count,
            'thread_count': thread_count
        }
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        logger.info("Performance monitoring loop started")
        
        while self.is_monitoring:
            try:
                # Collect and record system metrics
                system_metrics = self._collect_system_metrics()
                self.record_system_metrics(system_metrics)
                
                # Cleanup old data periodically
                if datetime.now().minute == 0:  # Once per hour
                    self.cleanup_old_data()
                
                time.sleep(self.monitor_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(self.monitor_interval)
        
        logger.info("Performance monitoring loop stopped")
    
    def _check_alerts(self, metric_name: str, value: float):
        """Check if any alerts should be triggered"""
        for alert in self.alerts:
            if alert.name in metric_name or metric_name.endswith(alert.name.replace('_', '')):
                alert.check_and_trigger(value)
    
    def _setup_database(self):
        """Setup SQLite database for persistent storage"""
        try:
            # Create directory if it doesn't exist
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS performance_metrics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        value REAL NOT NULL,
                        timestamp TEXT NOT NULL,
                        category TEXT NOT NULL,
                        tags TEXT
                    )
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_metrics_name_timestamp 
                    ON performance_metrics(name, timestamp)
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_metrics_category_timestamp 
                    ON performance_metrics(category, timestamp)
                ''')
            
            logger.info(f"Performance metrics database initialized: {self.db_path}")
            
        except Exception as e:
            logger.error(f"Failed to setup performance database: {e}")
    
    def _store_metric_to_db(self, metric: PerformanceMetric):
        """Store metric to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT INTO performance_metrics 
                    (name, value, timestamp, category, tags)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    metric.name,
                    metric.value,
                    metric.timestamp.isoformat(),
                    metric.category,
                    json.dumps(metric.tags)
                ))
        except Exception as e:
            logger.error(f"Failed to store metric to database: {e}")
    
    def _cleanup_database(self, cutoff_time: datetime):
        """Clean up old database records"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    DELETE FROM performance_metrics 
                    WHERE timestamp < ?
                ''', (cutoff_time.isoformat(),))
        except Exception as e:
            logger.error(f"Failed to cleanup database: {e}")


# Context manager for performance timing
class PerformanceTimer:
    """Context manager for timing operations"""
    
    def __init__(self, monitor: PerformanceMonitor, metric_name: str, 
                 category: str = "general", tags: Optional[Dict[str, str]] = None):
        self.monitor = monitor
        self.metric_name = metric_name
        self.category = category
        self.tags = tags or {}
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            duration = time.time() - self.start_time
            self.monitor.record_metric(
                self.metric_name,
                duration,
                self.category,
                self.tags
            )


# Global performance monitor instance
_performance_monitor = None


def initialize_performance_monitor(retention_days: int = 7, 
                                 db_path: Optional[str] = None) -> bool:
    """Initialize the global performance monitor"""
    global _performance_monitor
    
    try:
        _performance_monitor = PerformanceMonitor(retention_days, db_path)
        _performance_monitor.start_monitoring()
        return True
    except Exception as e:
        logger.error(f"Failed to initialize performance monitor: {e}")
        return False


def get_performance_monitor() -> Optional[PerformanceMonitor]:
    """Get the global performance monitor instance"""
    return _performance_monitor


def record_performance_metric(name: str, value: float, category: str = "general", 
                            tags: Optional[Dict[str, str]] = None):
    """Record a performance metric (convenience function)"""
    monitor = get_performance_monitor()
    if monitor:
        monitor.record_metric(name, value, category, tags)


def time_operation(metric_name: str, category: str = "general", 
                  tags: Optional[Dict[str, str]] = None):
    """Decorator for timing operations"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            if monitor:
                with PerformanceTimer(monitor, metric_name, category, tags):
                    return func(*args, **kwargs)
            else:
                return func(*args, **kwargs)
        return wrapper
    return decorator
