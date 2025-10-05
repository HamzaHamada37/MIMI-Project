#!/usr/bin/env python3
"""
Load Testing and Performance Benchmarking System

This module provides comprehensive load testing including:
- Concurrent user simulation
- API endpoint stress testing
- Database performance testing
- Memory and CPU load testing
- Performance regression detection
- Detailed performance reporting

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import logging
import asyncio
import aiohttp
import time
import threading
import statistics
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
import random
import concurrent.futures
from pathlib import Path
import psutil

logger = logging.getLogger(__name__)


@dataclass
class LoadTestResult:
    """Individual load test result"""
    test_name: str
    start_time: datetime
    end_time: datetime
    duration: float
    success: bool
    response_time: float
    status_code: Optional[int] = None
    error_message: Optional[str] = None
    response_size: int = 0
    
    @property
    def is_success(self) -> bool:
        return self.success and (self.status_code is None or 200 <= self.status_code < 400)


@dataclass
class LoadTestSummary:
    """Load test summary statistics"""
    test_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    total_duration: float
    min_response_time: float
    max_response_time: float
    avg_response_time: float
    median_response_time: float
    p95_response_time: float
    p99_response_time: float
    requests_per_second: float
    success_rate: float
    total_data_transferred: int
    errors: Dict[str, int] = field(default_factory=dict)
    
    @classmethod
    def from_results(cls, test_name: str, results: List[LoadTestResult]) -> 'LoadTestSummary':
        """Create summary from test results"""
        if not results:
            return cls(
                test_name=test_name,
                total_requests=0,
                successful_requests=0,
                failed_requests=0,
                total_duration=0,
                min_response_time=0,
                max_response_time=0,
                avg_response_time=0,
                median_response_time=0,
                p95_response_time=0,
                p99_response_time=0,
                requests_per_second=0,
                success_rate=0,
                total_data_transferred=0
            )
        
        successful_results = [r for r in results if r.is_success]
        response_times = [r.response_time for r in results]
        
        total_duration = max(r.end_time for r in results) - min(r.start_time for r in results)
        total_duration_seconds = total_duration.total_seconds()
        
        # Calculate percentiles
        sorted_times = sorted(response_times)
        p95_index = int(0.95 * len(sorted_times))
        p99_index = int(0.99 * len(sorted_times))
        
        # Count errors
        errors = {}
        for result in results:
            if not result.is_success:
                error_key = result.error_message or f"HTTP_{result.status_code}"
                errors[error_key] = errors.get(error_key, 0) + 1
        
        return cls(
            test_name=test_name,
            total_requests=len(results),
            successful_requests=len(successful_results),
            failed_requests=len(results) - len(successful_results),
            total_duration=total_duration_seconds,
            min_response_time=min(response_times) if response_times else 0,
            max_response_time=max(response_times) if response_times else 0,
            avg_response_time=statistics.mean(response_times) if response_times else 0,
            median_response_time=statistics.median(response_times) if response_times else 0,
            p95_response_time=sorted_times[p95_index] if sorted_times else 0,
            p99_response_time=sorted_times[p99_index] if sorted_times else 0,
            requests_per_second=len(results) / max(total_duration_seconds, 0.001),
            success_rate=(len(successful_results) / len(results) * 100) if results else 0,
            total_data_transferred=sum(r.response_size for r in results),
            errors=errors
        )


class LoadTestScenario:
    """Load test scenario definition"""
    
    def __init__(self, name: str, url: str, method: str = 'GET', 
                 headers: Optional[Dict[str, str]] = None,
                 data: Optional[Dict[str, Any]] = None,
                 weight: float = 1.0):
        self.name = name
        self.url = url
        self.method = method.upper()
        self.headers = headers or {}
        self.data = data
        self.weight = weight


class LoadTester:
    """
    Comprehensive load testing system
    """
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        """
        Initialize load tester
        
        Args:
            base_url: Base URL for testing
        """
        self.base_url = base_url.rstrip('/')
        self.scenarios: List[LoadTestScenario] = []
        self.results: List[LoadTestResult] = []
        self.system_metrics: List[Dict[str, Any]] = []
        
        # Default scenarios for budget elasticity system
        self._setup_default_scenarios()
        
        logger.info(f"LoadTester initialized for {base_url}")
    
    def _setup_default_scenarios(self):
        """Setup default test scenarios"""
        # Home page
        self.add_scenario("home_page", "/", "GET")
        
        # Budget elasticity page
        self.add_scenario("budget_elasticity_page", "/budget-elasticity", "GET")
        
        # API endpoints
        self.add_scenario("predict_elasticity", "/api/predict-elasticity", "POST", 
                         headers={"Content-Type": "application/json"},
                         data={
                             "city": "Casablanca",
                             "sector": "Technology",
                             "bank": "BMCE",
                             "campaign_type": "Email",
                             "budget_allocated": 5000.0,
                             "client_count": 1000
                         })
        
        self.add_scenario("optimize_budget", "/api/optimize-budget", "POST",
                         headers={"Content-Type": "application/json"},
                         data={
                             "total_budget": 50000.0,
                             "objectives": ["maximize_roi", "minimize_risk"]
                         })
        
        # Database status
        self.add_scenario("database_status", "/api/database/status", "GET")
        
        # Model status
        self.add_scenario("model_status", "/api/model/status", "GET")
    
    def add_scenario(self, name: str, endpoint: str, method: str = 'GET',
                    headers: Optional[Dict[str, str]] = None,
                    data: Optional[Dict[str, Any]] = None,
                    weight: float = 1.0):
        """Add a test scenario"""
        url = f"{self.base_url}{endpoint}"
        scenario = LoadTestScenario(name, url, method, headers, data, weight)
        self.scenarios.append(scenario)
        logger.info(f"Added test scenario: {name}")
    
    async def run_load_test(self, concurrent_users: int = 10, 
                           duration_seconds: int = 60,
                           ramp_up_seconds: int = 10) -> Dict[str, LoadTestSummary]:
        """
        Run comprehensive load test
        
        Args:
            concurrent_users: Number of concurrent users to simulate
            duration_seconds: Test duration in seconds
            ramp_up_seconds: Ramp-up time in seconds
            
        Returns:
            Dictionary of test summaries by scenario name
        """
        logger.info(f"Starting load test: {concurrent_users} users, {duration_seconds}s duration")
        
        # Clear previous results
        self.results.clear()
        self.system_metrics.clear()
        
        # Start system monitoring
        monitor_task = asyncio.create_task(self._monitor_system_metrics(duration_seconds + ramp_up_seconds))
        
        # Create semaphore to limit concurrent requests
        semaphore = asyncio.Semaphore(concurrent_users)
        
        # Calculate user spawn rate
        spawn_rate = concurrent_users / ramp_up_seconds if ramp_up_seconds > 0 else concurrent_users
        
        # Start load test
        start_time = datetime.now()
        end_time = start_time + timedelta(seconds=duration_seconds + ramp_up_seconds)
        
        tasks = []
        user_count = 0
        
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            while datetime.now() < end_time:
                # Spawn users during ramp-up period
                if user_count < concurrent_users and datetime.now() < start_time + timedelta(seconds=ramp_up_seconds):
                    for _ in range(min(int(spawn_rate), concurrent_users - user_count)):
                        task = asyncio.create_task(self._simulate_user(session, semaphore, end_time))
                        tasks.append(task)
                        user_count += 1
                
                await asyncio.sleep(1)
            
            # Wait for all user tasks to complete
            await asyncio.gather(*tasks, return_exceptions=True)
        
        # Stop system monitoring
        monitor_task.cancel()
        
        # Generate summaries
        summaries = self._generate_summaries()
        
        logger.info(f"Load test completed: {len(self.results)} requests executed")
        return summaries
    
    async def _simulate_user(self, session: aiohttp.ClientSession, 
                           semaphore: asyncio.Semaphore, end_time: datetime):
        """Simulate a single user's behavior"""
        while datetime.now() < end_time:
            # Select scenario based on weight
            scenario = self._select_weighted_scenario()
            
            async with semaphore:
                await self._execute_scenario(session, scenario)
            
            # Random think time between requests (1-5 seconds)
            think_time = random.uniform(1, 5)
            await asyncio.sleep(think_time)
    
    async def _execute_scenario(self, session: aiohttp.ClientSession, 
                              scenario: LoadTestScenario):
        """Execute a single test scenario"""
        start_time = datetime.now()
        
        try:
            # Prepare request
            kwargs = {
                'headers': scenario.headers,
                'timeout': aiohttp.ClientTimeout(total=30)
            }
            
            if scenario.data:
                if scenario.method in ['POST', 'PUT', 'PATCH']:
                    kwargs['json'] = scenario.data
            
            # Execute request
            async with session.request(scenario.method, scenario.url, **kwargs) as response:
                response_text = await response.text()
                end_time = datetime.now()
                
                # Record result
                result = LoadTestResult(
                    test_name=scenario.name,
                    start_time=start_time,
                    end_time=end_time,
                    duration=(end_time - start_time).total_seconds(),
                    success=True,
                    response_time=(end_time - start_time).total_seconds(),
                    status_code=response.status,
                    response_size=len(response_text.encode('utf-8'))
                )
                
                self.results.append(result)
                
        except Exception as e:
            end_time = datetime.now()
            
            # Record error
            result = LoadTestResult(
                test_name=scenario.name,
                start_time=start_time,
                end_time=end_time,
                duration=(end_time - start_time).total_seconds(),
                success=False,
                response_time=(end_time - start_time).total_seconds(),
                error_message=str(e)
            )
            
            self.results.append(result)
    
    def _select_weighted_scenario(self) -> LoadTestScenario:
        """Select scenario based on weights"""
        if not self.scenarios:
            raise ValueError("No test scenarios defined")
        
        # Simple weighted random selection
        total_weight = sum(s.weight for s in self.scenarios)
        random_value = random.uniform(0, total_weight)
        
        current_weight = 0
        for scenario in self.scenarios:
            current_weight += scenario.weight
            if random_value <= current_weight:
                return scenario
        
        return self.scenarios[-1]  # Fallback
    
    async def _monitor_system_metrics(self, duration_seconds: int):
        """Monitor system metrics during load test"""
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            try:
                metrics = {
                    'timestamp': datetime.now().isoformat(),
                    'cpu_percent': psutil.cpu_percent(interval=1),
                    'memory_percent': psutil.virtual_memory().percent,
                    'memory_used_mb': psutil.virtual_memory().used / (1024 * 1024),
                    'disk_io_read_mb': psutil.disk_io_counters().read_bytes / (1024 * 1024),
                    'disk_io_write_mb': psutil.disk_io_counters().write_bytes / (1024 * 1024),
                    'network_bytes_sent': psutil.net_io_counters().bytes_sent,
                    'network_bytes_recv': psutil.net_io_counters().bytes_recv,
                    'active_connections': len(psutil.net_connections()),
                    'process_count': len(psutil.pids())
                }
                
                self.system_metrics.append(metrics)
                await asyncio.sleep(5)  # Collect metrics every 5 seconds
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error collecting system metrics: {e}")
                await asyncio.sleep(5)
    
    def _generate_summaries(self) -> Dict[str, LoadTestSummary]:
        """Generate test summaries by scenario"""
        summaries = {}
        
        # Group results by scenario
        scenario_results = {}
        for result in self.results:
            if result.test_name not in scenario_results:
                scenario_results[result.test_name] = []
            scenario_results[result.test_name].append(result)
        
        # Generate summary for each scenario
        for scenario_name, results in scenario_results.items():
            summaries[scenario_name] = LoadTestSummary.from_results(scenario_name, results)
        
        return summaries
    
    def run_stress_test(self, max_users: int = 100, step_size: int = 10, 
                       step_duration: int = 30) -> Dict[str, Any]:
        """
        Run stress test with gradually increasing load
        
        Args:
            max_users: Maximum number of concurrent users
            step_size: User increase per step
            step_duration: Duration of each step in seconds
            
        Returns:
            Stress test results
        """
        logger.info(f"Starting stress test: 0 to {max_users} users, {step_size} user steps")
        
        stress_results = {
            'test_type': 'stress_test',
            'max_users': max_users,
            'step_size': step_size,
            'step_duration': step_duration,
            'steps': [],
            'breaking_point': None,
            'timestamp': datetime.now().isoformat()
        }
        
        for users in range(step_size, max_users + 1, step_size):
            logger.info(f"Testing with {users} concurrent users...")
            
            # Run load test for this step
            step_results = asyncio.run(self.run_load_test(
                concurrent_users=users,
                duration_seconds=step_duration,
                ramp_up_seconds=5
            ))
            
            # Calculate overall metrics for this step
            total_requests = sum(summary.total_requests for summary in step_results.values())
            total_successful = sum(summary.successful_requests for summary in step_results.values())
            avg_response_time = statistics.mean([
                summary.avg_response_time for summary in step_results.values()
                if summary.total_requests > 0
            ]) if step_results else 0
            
            success_rate = (total_successful / total_requests * 100) if total_requests > 0 else 0
            
            step_data = {
                'concurrent_users': users,
                'total_requests': total_requests,
                'successful_requests': total_successful,
                'success_rate': success_rate,
                'avg_response_time': avg_response_time,
                'requests_per_second': sum(summary.requests_per_second for summary in step_results.values()),
                'scenarios': {name: summary.__dict__ for name, summary in step_results.items()}
            }
            
            stress_results['steps'].append(step_data)
            
            # Check for breaking point (success rate < 95% or avg response time > 5s)
            if success_rate < 95 or avg_response_time > 5.0:
                stress_results['breaking_point'] = {
                    'users': users,
                    'success_rate': success_rate,
                    'avg_response_time': avg_response_time
                }
                logger.warning(f"Breaking point detected at {users} users")
                break
            
            # Brief pause between steps
            time.sleep(5)
        
        return stress_results
    
    def generate_report(self, summaries: Dict[str, LoadTestSummary], 
                       output_file: Optional[str] = None) -> str:
        """Generate detailed performance report"""
        report_lines = []
        
        # Header
        report_lines.append("=" * 80)
        report_lines.append("BUDGET ELASTICITY SYSTEM - LOAD TEST REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Overall summary
        total_requests = sum(s.total_requests for s in summaries.values())
        total_successful = sum(s.successful_requests for s in summaries.values())
        overall_success_rate = (total_successful / total_requests * 100) if total_requests > 0 else 0
        
        report_lines.append("OVERALL SUMMARY")
        report_lines.append("-" * 40)
        report_lines.append(f"Total Requests: {total_requests:,}")
        report_lines.append(f"Successful Requests: {total_successful:,}")
        report_lines.append(f"Overall Success Rate: {overall_success_rate:.2f}%")
        report_lines.append("")
        
        # Scenario details
        report_lines.append("SCENARIO DETAILS")
        report_lines.append("-" * 40)
        
        for name, summary in summaries.items():
            report_lines.append(f"\n{name.upper()}")
            report_lines.append(f"  Requests: {summary.total_requests:,}")
            report_lines.append(f"  Success Rate: {summary.success_rate:.2f}%")
            report_lines.append(f"  Avg Response Time: {summary.avg_response_time:.3f}s")
            report_lines.append(f"  P95 Response Time: {summary.p95_response_time:.3f}s")
            report_lines.append(f"  Requests/Second: {summary.requests_per_second:.2f}")
            
            if summary.errors:
                report_lines.append("  Errors:")
                for error, count in summary.errors.items():
                    report_lines.append(f"    {error}: {count}")
        
        # System metrics summary
        if self.system_metrics:
            report_lines.append("\nSYSTEM METRICS")
            report_lines.append("-" * 40)
            
            cpu_values = [m['cpu_percent'] for m in self.system_metrics]
            memory_values = [m['memory_percent'] for m in self.system_metrics]
            
            report_lines.append(f"CPU Usage - Avg: {statistics.mean(cpu_values):.1f}%, Max: {max(cpu_values):.1f}%")
            report_lines.append(f"Memory Usage - Avg: {statistics.mean(memory_values):.1f}%, Max: {max(memory_values):.1f}%")
        
        # Performance recommendations
        report_lines.append("\nPERFORMANCE RECOMMENDATIONS")
        report_lines.append("-" * 40)
        
        for name, summary in summaries.items():
            if summary.avg_response_time > 0.5:
                report_lines.append(f"⚠️  {name}: High response time ({summary.avg_response_time:.3f}s)")
            
            if summary.success_rate < 99:
                report_lines.append(f"⚠️  {name}: Low success rate ({summary.success_rate:.2f}%)")
        
        report_content = "\n".join(report_lines)
        
        # Save to file if specified
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w') as f:
                f.write(report_content)
            logger.info(f"Performance report saved to: {output_file}")
        
        return report_content
    
    def save_results_json(self, summaries: Dict[str, LoadTestSummary], 
                         output_file: str):
        """Save results to JSON file"""
        results_data = {
            'timestamp': datetime.now().isoformat(),
            'summaries': {name: summary.__dict__ for name, summary in summaries.items()},
            'system_metrics': self.system_metrics,
            'test_configuration': {
                'base_url': self.base_url,
                'scenarios': [
                    {
                        'name': s.name,
                        'url': s.url,
                        'method': s.method,
                        'weight': s.weight
                    }
                    for s in self.scenarios
                ]
            }
        }
        
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)
        
        logger.info(f"Results saved to JSON: {output_file}")


# Convenience functions for quick testing
async def quick_load_test(base_url: str = "http://localhost:5000", 
                         users: int = 10, duration: int = 60) -> Dict[str, LoadTestSummary]:
    """Run a quick load test"""
    tester = LoadTester(base_url)
    return await tester.run_load_test(users, duration)


def run_performance_benchmark(base_url: str = "http://localhost:5000") -> str:
    """Run comprehensive performance benchmark"""
    tester = LoadTester(base_url)
    
    # Run load test
    logger.info("Running load test...")
    summaries = asyncio.run(tester.run_load_test(concurrent_users=20, duration_seconds=120))
    
    # Generate report
    report = tester.generate_report(summaries, "performance/load_test_report.txt")
    tester.save_results_json(summaries, "performance/load_test_results.json")
    
    return report
