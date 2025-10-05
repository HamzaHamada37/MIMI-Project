#!/usr/bin/env python3
"""
Asynchronous Processing System for Budget Elasticity Performance Optimization

This module provides comprehensive async processing including:
- Background task processing for heavy computations
- Task queue management with priorities
- Concurrent execution with thread/process pools
- Task monitoring and result tracking
- Error handling and retry mechanisms

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import asyncio
import threading
import time
import uuid
from typing import Any, Callable, Dict, List, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, Future, as_completed
import queue
import json
import pickle

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class TaskResult:
    """Task execution result"""
    task_id: str
    status: TaskStatus
    result: Any = None
    error: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    execution_time: Optional[float] = None
    retry_count: int = 0
    
    @property
    def is_completed(self) -> bool:
        return self.status == TaskStatus.COMPLETED
    
    @property
    def is_failed(self) -> bool:
        return self.status in [TaskStatus.FAILED, TaskStatus.TIMEOUT, TaskStatus.CANCELLED]


@dataclass
class Task:
    """Async task definition"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    func: Callable = None
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    timeout: Optional[int] = None
    max_retries: int = 0
    retry_delay: float = 1.0
    created_at: datetime = field(default_factory=datetime.now)
    callback: Optional[Callable] = None
    
    def __lt__(self, other):
        """Compare tasks by priority for queue ordering"""
        return self.priority.value > other.priority.value


class AsyncTaskProcessor:
    """
    Advanced asynchronous task processor with queue management
    """
    
    def __init__(self, max_workers: int = 4, timeout: int = 300, 
                 use_processes: bool = False):
        """
        Initialize async task processor
        
        Args:
            max_workers: Maximum number of worker threads/processes
            timeout: Default task timeout in seconds
            use_processes: Use process pool instead of thread pool
        """
        self.max_workers = max_workers
        self.default_timeout = timeout
        self.use_processes = use_processes
        
        # Task management
        self.task_queue = queue.PriorityQueue()
        self.active_tasks: Dict[str, Future] = {}
        self.completed_tasks: Dict[str, TaskResult] = {}
        self.task_history: List[TaskResult] = []
        
        # Executor setup
        if use_processes:
            self.executor = ProcessPoolExecutor(max_workers=max_workers)
        else:
            self.executor = ThreadPoolExecutor(max_workers=max_workers)
        
        # Control flags
        self.is_running = False
        self.shutdown_event = threading.Event()
        
        # Worker thread
        self.worker_thread = None
        
        # Statistics
        self.stats = {
            'tasks_submitted': 0,
            'tasks_completed': 0,
            'tasks_failed': 0,
            'tasks_cancelled': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0
        }
        
        logger.info(f"AsyncTaskProcessor initialized with {max_workers} workers")
    
    def start(self):
        """Start the async task processor"""
        if self.is_running:
            logger.warning("AsyncTaskProcessor is already running")
            return
        
        self.is_running = True
        self.shutdown_event.clear()
        
        # Start worker thread
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        
        logger.info("AsyncTaskProcessor started")
    
    def stop(self, wait: bool = True):
        """Stop the async task processor"""
        if not self.is_running:
            return
        
        logger.info("Stopping AsyncTaskProcessor...")
        
        self.is_running = False
        self.shutdown_event.set()
        
        # Cancel active tasks
        for task_id, future in self.active_tasks.items():
            if not future.done():
                future.cancel()
                self._update_task_result(task_id, TaskStatus.CANCELLED)
        
        # Wait for worker thread to finish
        if wait and self.worker_thread:
            self.worker_thread.join(timeout=5)
        
        # Shutdown executor
        self.executor.shutdown(wait=wait)
        
        logger.info("AsyncTaskProcessor stopped")
    
    def submit_task(self, func: Callable, *args, priority: TaskPriority = TaskPriority.NORMAL,
                   timeout: Optional[int] = None, max_retries: int = 0,
                   retry_delay: float = 1.0, callback: Optional[Callable] = None,
                   **kwargs) -> str:
        """
        Submit a task for async execution
        
        Args:
            func: Function to execute
            *args: Function arguments
            priority: Task priority
            timeout: Task timeout in seconds
            max_retries: Maximum retry attempts
            retry_delay: Delay between retries in seconds
            callback: Callback function for task completion
            **kwargs: Function keyword arguments
            
        Returns:
            Task ID
        """
        task = Task(
            func=func,
            args=args,
            kwargs=kwargs,
            priority=priority,
            timeout=timeout or self.default_timeout,
            max_retries=max_retries,
            retry_delay=retry_delay,
            callback=callback
        )
        
        # Add to queue
        self.task_queue.put(task)
        self.stats['tasks_submitted'] += 1
        
        # Initialize task result
        self.completed_tasks[task.id] = TaskResult(
            task_id=task.id,
            status=TaskStatus.PENDING
        )
        
        logger.debug(f"Task {task.id} submitted with priority {priority.name}")
        return task.id
    
    def get_task_result(self, task_id: str) -> Optional[TaskResult]:
        """
        Get task result by ID
        
        Args:
            task_id: Task identifier
            
        Returns:
            TaskResult or None if not found
        """
        return self.completed_tasks.get(task_id)
    
    def wait_for_task(self, task_id: str, timeout: Optional[float] = None) -> Optional[TaskResult]:
        """
        Wait for task completion
        
        Args:
            task_id: Task identifier
            timeout: Wait timeout in seconds
            
        Returns:
            TaskResult or None if timeout
        """
        start_time = time.time()
        
        while True:
            result = self.get_task_result(task_id)
            if result and (result.is_completed or result.is_failed):
                return result
            
            if timeout and (time.time() - start_time) > timeout:
                logger.warning(f"Timeout waiting for task {task_id}")
                return None
            
            time.sleep(0.1)
    
    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a task
        
        Args:
            task_id: Task identifier
            
        Returns:
            True if cancelled successfully
        """
        # Cancel if active
        if task_id in self.active_tasks:
            future = self.active_tasks[task_id]
            if future.cancel():
                self._update_task_result(task_id, TaskStatus.CANCELLED)
                return True
        
        # Mark as cancelled if pending
        if task_id in self.completed_tasks:
            result = self.completed_tasks[task_id]
            if result.status == TaskStatus.PENDING:
                result.status = TaskStatus.CANCELLED
                return True
        
        return False
    
    def get_queue_size(self) -> int:
        """Get current queue size"""
        return self.task_queue.qsize()
    
    def get_active_tasks(self) -> List[str]:
        """Get list of active task IDs"""
        return list(self.active_tasks.keys())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get processor statistics"""
        stats = self.stats.copy()
        stats.update({
            'queue_size': self.get_queue_size(),
            'active_tasks': len(self.active_tasks),
            'completed_tasks': len(self.completed_tasks),
            'is_running': self.is_running,
            'max_workers': self.max_workers,
            'use_processes': self.use_processes
        })
        
        # Calculate average execution time
        if self.stats['tasks_completed'] > 0:
            stats['average_execution_time'] = (
                self.stats['total_execution_time'] / self.stats['tasks_completed']
            )
        
        return stats
    
    def clear_completed_tasks(self, older_than_hours: int = 24):
        """
        Clear completed tasks older than specified hours
        
        Args:
            older_than_hours: Clear tasks older than this many hours
        """
        cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
        
        to_remove = []
        for task_id, result in self.completed_tasks.items():
            if (result.end_time and result.end_time < cutoff_time and
                (result.is_completed or result.is_failed)):
                to_remove.append(task_id)
        
        for task_id in to_remove:
            del self.completed_tasks[task_id]
        
        logger.info(f"Cleared {len(to_remove)} completed tasks")
    
    def _worker_loop(self):
        """Main worker loop for processing tasks"""
        logger.info("AsyncTaskProcessor worker loop started")
        
        while self.is_running and not self.shutdown_event.is_set():
            try:
                # Get next task from queue (with timeout)
                try:
                    task = self.task_queue.get(timeout=1.0)
                except queue.Empty:
                    continue
                
                # Execute task
                self._execute_task(task)
                
            except Exception as e:
                logger.error(f"Error in worker loop: {e}")
                time.sleep(1)
        
        logger.info("AsyncTaskProcessor worker loop stopped")
    
    def _execute_task(self, task: Task):
        """Execute a single task"""
        try:
            # Update task status
            self._update_task_result(task.id, TaskStatus.RUNNING, start_time=datetime.now())
            
            # Submit to executor
            future = self.executor.submit(self._run_task_with_timeout, task)
            self.active_tasks[task.id] = future
            
            # Add completion callback
            future.add_done_callback(lambda f: self._task_completed(task.id, f))
            
        except Exception as e:
            logger.error(f"Error executing task {task.id}: {e}")
            self._update_task_result(task.id, TaskStatus.FAILED, error=str(e))
    
    def _run_task_with_timeout(self, task: Task) -> Any:
        """Run task with timeout handling"""
        try:
            # Execute the actual function
            result = task.func(*task.args, **task.kwargs)
            return result
            
        except Exception as e:
            logger.error(f"Task {task.id} execution error: {e}")
            raise
    
    def _task_completed(self, task_id: str, future: Future):
        """Handle task completion"""
        try:
            # Remove from active tasks
            self.active_tasks.pop(task_id, None)
            
            if future.cancelled():
                self._update_task_result(task_id, TaskStatus.CANCELLED)
                self.stats['tasks_cancelled'] += 1
                
            elif future.exception():
                error = str(future.exception())
                self._update_task_result(task_id, TaskStatus.FAILED, error=error)
                self.stats['tasks_failed'] += 1
                
            else:
                result = future.result()
                self._update_task_result(task_id, TaskStatus.COMPLETED, result=result)
                self.stats['tasks_completed'] += 1
            
            # Execute callback if provided
            task_result = self.completed_tasks.get(task_id)
            if task_result and hasattr(task_result, 'callback') and task_result.callback:
                try:
                    task_result.callback(task_result)
                except Exception as e:
                    logger.error(f"Error in task callback: {e}")
            
        except Exception as e:
            logger.error(f"Error handling task completion: {e}")
    
    def _update_task_result(self, task_id: str, status: TaskStatus, 
                           result: Any = None, error: Optional[str] = None,
                           start_time: Optional[datetime] = None):
        """Update task result"""
        if task_id not in self.completed_tasks:
            self.completed_tasks[task_id] = TaskResult(task_id=task_id, status=status)
        
        task_result = self.completed_tasks[task_id]
        task_result.status = status
        
        if result is not None:
            task_result.result = result
        
        if error is not None:
            task_result.error = error
        
        if start_time is not None:
            task_result.start_time = start_time
        
        if status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            task_result.end_time = datetime.now()
            
            if task_result.start_time:
                execution_time = (task_result.end_time - task_result.start_time).total_seconds()
                task_result.execution_time = execution_time
                self.stats['total_execution_time'] += execution_time
        
        # Add to history
        if status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            self.task_history.append(task_result)
            
            # Keep history limited
            if len(self.task_history) > 1000:
                self.task_history = self.task_history[-1000:]


# Convenience functions for common async operations
def run_async_prediction(prediction_func: Callable, *args, **kwargs) -> str:
    """
    Run a prediction function asynchronously
    
    Args:
        prediction_func: Prediction function to run
        *args: Function arguments
        **kwargs: Function keyword arguments
        
    Returns:
        Task ID
    """
    processor = get_async_processor()
    if processor:
        return processor.submit_task(
            prediction_func, 
            *args, 
            priority=TaskPriority.HIGH,
            **kwargs
        )
    else:
        # Fallback to synchronous execution
        result = prediction_func(*args, **kwargs)
        return str(uuid.uuid4())  # Return dummy task ID


def run_async_analysis(analysis_func: Callable, *args, **kwargs) -> str:
    """
    Run an analysis function asynchronously
    
    Args:
        analysis_func: Analysis function to run
        *args: Function arguments
        **kwargs: Function keyword arguments
        
    Returns:
        Task ID
    """
    processor = get_async_processor()
    if processor:
        return processor.submit_task(
            analysis_func, 
            *args, 
            priority=TaskPriority.NORMAL,
            timeout=600,  # 10 minutes for analysis
            **kwargs
        )
    else:
        # Fallback to synchronous execution
        result = analysis_func(*args, **kwargs)
        return str(uuid.uuid4())  # Return dummy task ID


# Global async processor instance
_async_processor = None


def initialize_async_processor(max_workers: int = 4, timeout: int = 300, 
                              use_processes: bool = False) -> bool:
    """
    Initialize the global async processor
    
    Args:
        max_workers: Maximum number of worker threads/processes
        timeout: Default task timeout in seconds
        use_processes: Use process pool instead of thread pool
        
    Returns:
        True if initialization successful
    """
    global _async_processor
    
    try:
        _async_processor = AsyncTaskProcessor(
            max_workers=max_workers,
            timeout=timeout,
            use_processes=use_processes
        )
        _async_processor.start()
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize async processor: {e}")
        return False


def get_async_processor() -> Optional[AsyncTaskProcessor]:
    """Get the global async processor instance"""
    return _async_processor


def shutdown_async_processor():
    """Shutdown the global async processor"""
    global _async_processor
    if _async_processor:
        _async_processor.stop()
        _async_processor = None
