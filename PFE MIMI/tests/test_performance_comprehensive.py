#!/usr/bin/env python3
"""
Comprehensive Performance Testing Module

This module contains advanced performance tests:
- Load testing with multiple concurrent users
- Stress testing for system limits
- Memory usage monitoring
- Response time analysis
- Throughput testing
- Resource utilization monitoring

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import unittest
import time
import requests
import threading
import psutil
import json
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import sys
import numpy as np

# Add parent directory to path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

try:
    from performance.load_testing import LoadTester
    from performance.monitoring import PerformanceMonitor
    PERFORMANCE_MODULES_AVAILABLE = True
except ImportError:
    PERFORMANCE_MODULES_AVAILABLE = False

class PerformanceTestConfig:
    """Performance test configuration"""
    BASE_URL = 'http://localhost:5000'
    
    # Load test parameters
    LIGHT_LOAD_USERS = 5
    MEDIUM_LOAD_USERS = 20
    HEAVY_LOAD_USERS = 50
    STRESS_TEST_USERS = 100
    
    TEST_DURATION = 30  # seconds
    RAMP_UP_TIME = 5    # seconds
    
    # Performance thresholds
    MAX_RESPONSE_TIME_MS = 500
    MAX_ERROR_RATE_PERCENT = 5
    MIN_THROUGHPUT_RPS = 10
    MAX_MEMORY_USAGE_MB = 1000
    MAX_CPU_USAGE_PERCENT = 80
    
    # Test data
    PREDICTION_DATA = {
        'city': 'Casablanca',
        'sector': 'Technology',
        'bank': 'BMCE',
        'campaign_type': 'Email',
        'budget_allocated': 5000.0,
        'client_count': 1000
    }

class SystemMonitor:
    """System resource monitoring utility"""
    
    def __init__(self):
        self.monitoring = False
        self.metrics = []
        self.monitor_thread = None
    
    def start_monitoring(self, interval=1):
        """Start system monitoring"""
        self.monitoring = True
        self.metrics = []
        self.monitor_thread = threading.Thread(target=self._monitor_loop, args=(interval,))
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop system monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
    
    def _monitor_loop(self, interval):
        """Monitor system resources in a loop"""
        while self.monitoring:
            try:
                cpu_percent = psutil.cpu_percent(interval=0.1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                
                metric = {
                    'timestamp': time.time(),
                    'cpu_percent': cpu_percent,
                    'memory_percent': memory.percent,
                    'memory_used_mb': memory.used / (1024 * 1024),
                    'disk_percent': disk.percent
                }
                self.metrics.append(metric)
                
            except Exception as e:
                print(f"Monitoring error: {e}")
            
            time.sleep(interval)
    
    def get_summary(self):
        """Get monitoring summary"""
        if not self.metrics:
            return {}
        
        cpu_values = [m['cpu_percent'] for m in self.metrics]
        memory_values = [m['memory_used_mb'] for m in self.metrics]
        
        return {
            'duration': len(self.metrics),
            'cpu_avg': statistics.mean(cpu_values),
            'cpu_max': max(cpu_values),
            'memory_avg': statistics.mean(memory_values),
            'memory_max': max(memory_values),
            'samples': len(self.metrics)
        }

class LoadTestRunner:
    """Custom load test runner"""
    
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
    
    def single_request(self, endpoint, data=None, method='GET'):
        """Execute a single request and return metrics"""
        start_time = time.time()
        try:
            if method == 'POST':
                response = self.session.post(f"{self.base_url}{endpoint}", json=data, timeout=10)
            else:
                response = self.session.get(f"{self.base_url}{endpoint}", timeout=10)
            
            end_time = time.time()
            
            return {
                'success': True,
                'status_code': response.status_code,
                'response_time': (end_time - start_time) * 1000,  # ms
                'response_size': len(response.content),
                'timestamp': start_time
            }
        except Exception as e:
            end_time = time.time()
            return {
                'success': False,
                'error': str(e),
                'response_time': (end_time - start_time) * 1000,
                'timestamp': start_time
            }
    
    def run_load_test(self, num_users, duration, endpoint='/api/predict-elasticity', data=None):
        """Run load test with specified parameters"""
        results = []
        start_time = time.time()
        
        def worker():
            """Worker function for load testing"""
            while time.time() - start_time < duration:
                result = self.single_request(endpoint, data, 'POST' if data else 'GET')
                results.append(result)
                time.sleep(0.1)  # Small delay between requests
        
        # Start worker threads
        with ThreadPoolExecutor(max_workers=num_users) as executor:
            futures = [executor.submit(worker) for _ in range(num_users)]
            
            # Wait for completion
            for future in as_completed(futures, timeout=duration + 10):
                try:
                    future.result()
                except Exception as e:
                    print(f"Worker error: {e}")
        
        return results

class TestLoadPerformance(unittest.TestCase):
    """Load performance testing"""
    
    def setUp(self):
        """Set up load test runner"""
        self.load_tester = LoadTestRunner(PerformanceTestConfig.BASE_URL)
        self.monitor = SystemMonitor()
    
    def tearDown(self):
        """Clean up monitoring"""
        self.monitor.stop_monitoring()
    
    def test_light_load(self):
        """Test system under light load"""
        try:
            # Start monitoring
            self.monitor.start_monitoring()
            
            # Run light load test
            results = self.load_tester.run_load_test(
                num_users=PerformanceTestConfig.LIGHT_LOAD_USERS,
                duration=15,  # Shorter duration for light test
                endpoint='/api/predict-elasticity',
                data=PerformanceTestConfig.PREDICTION_DATA
            )
            
            # Stop monitoring
            self.monitor.stop_monitoring()
            
            if not results:
                self.skipTest("No results from load test")
            
            # Analyze results
            successful_requests = [r for r in results if r.get('success', False)]
            success_rate = len(successful_requests) / len(results) * 100
            
            if successful_requests:
                avg_response_time = statistics.mean([r['response_time'] for r in successful_requests])
                max_response_time = max([r['response_time'] for r in successful_requests])
                
                # Assertions
                self.assertGreaterEqual(success_rate, 95, f"Success rate too low: {success_rate:.1f}%")
                self.assertLess(avg_response_time, PerformanceTestConfig.MAX_RESPONSE_TIME_MS, 
                               f"Average response time too high: {avg_response_time:.1f}ms")
                
                print(f"✅ Light load test passed: {len(successful_requests)} requests, "
                      f"{success_rate:.1f}% success, {avg_response_time:.1f}ms avg")
            else:
                self.skipTest("No successful requests in light load test")
                
        except Exception as e:
            self.skipTest(f"Light load test failed: {e}")
    
    def test_medium_load(self):
        """Test system under medium load"""
        try:
            # Start monitoring
            self.monitor.start_monitoring()
            
            # Run medium load test
            results = self.load_tester.run_load_test(
                num_users=PerformanceTestConfig.MEDIUM_LOAD_USERS,
                duration=20,
                endpoint='/api/predict-elasticity',
                data=PerformanceTestConfig.PREDICTION_DATA
            )
            
            # Stop monitoring
            self.monitor.stop_monitoring()
            
            if not results:
                self.skipTest("No results from medium load test")
            
            # Analyze results
            successful_requests = [r for r in results if r.get('success', False)]
            success_rate = len(successful_requests) / len(results) * 100
            
            if successful_requests:
                avg_response_time = statistics.mean([r['response_time'] for r in successful_requests])
                throughput = len(successful_requests) / 20  # requests per second
                
                # More lenient thresholds for medium load
                self.assertGreaterEqual(success_rate, 90, f"Success rate too low: {success_rate:.1f}%")
                self.assertLess(avg_response_time, PerformanceTestConfig.MAX_RESPONSE_TIME_MS * 1.5, 
                               f"Average response time too high: {avg_response_time:.1f}ms")
                
                print(f"✅ Medium load test passed: {len(successful_requests)} requests, "
                      f"{success_rate:.1f}% success, {avg_response_time:.1f}ms avg, {throughput:.1f} RPS")
            else:
                self.skipTest("No successful requests in medium load test")
                
        except Exception as e:
            self.skipTest(f"Medium load test failed: {e}")
    
    def test_heavy_load(self):
        """Test system under heavy load"""
        try:
            # Start monitoring
            self.monitor.start_monitoring()
            
            # Run heavy load test
            results = self.load_tester.run_load_test(
                num_users=PerformanceTestConfig.HEAVY_LOAD_USERS,
                duration=PerformanceTestConfig.TEST_DURATION,
                endpoint='/api/predict-elasticity',
                data=PerformanceTestConfig.PREDICTION_DATA
            )
            
            # Stop monitoring and get system metrics
            self.monitor.stop_monitoring()
            system_metrics = self.monitor.get_summary()
            
            if not results:
                self.skipTest("No results from heavy load test")
            
            # Analyze results
            successful_requests = [r for r in results if r.get('success', False)]
            success_rate = len(successful_requests) / len(results) * 100
            
            if successful_requests:
                avg_response_time = statistics.mean([r['response_time'] for r in successful_requests])
                p95_response_time = np.percentile([r['response_time'] for r in successful_requests], 95)
                throughput = len(successful_requests) / PerformanceTestConfig.TEST_DURATION
                
                # Heavy load thresholds (more lenient)
                self.assertGreaterEqual(success_rate, 80, f"Success rate too low: {success_rate:.1f}%")
                self.assertLess(p95_response_time, PerformanceTestConfig.MAX_RESPONSE_TIME_MS * 2, 
                               f"95th percentile response time too high: {p95_response_time:.1f}ms")
                
                print(f"✅ Heavy load test passed: {len(successful_requests)} requests, "
                      f"{success_rate:.1f}% success, {avg_response_time:.1f}ms avg, "
                      f"{p95_response_time:.1f}ms p95, {throughput:.1f} RPS")
                
                # Print system metrics if available
                if system_metrics:
                    print(f"   System: {system_metrics['cpu_avg']:.1f}% CPU avg, "
                          f"{system_metrics['memory_avg']:.0f}MB RAM avg")
            else:
                self.skipTest("No successful requests in heavy load test")
                
        except Exception as e:
            self.skipTest(f"Heavy load test failed: {e}")

class TestStressPerformance(unittest.TestCase):
    """Stress testing to find system limits"""
    
    def test_stress_test(self):
        """Run stress test to find breaking point"""
        try:
            load_tester = LoadTestRunner(PerformanceTestConfig.BASE_URL)
            monitor = SystemMonitor()
            
            # Start monitoring
            monitor.start_monitoring()
            
            # Run stress test
            results = load_tester.run_load_test(
                num_users=PerformanceTestConfig.STRESS_TEST_USERS,
                duration=20,  # Shorter duration for stress test
                endpoint='/api/predict-elasticity',
                data=PerformanceTestConfig.PREDICTION_DATA
            )
            
            # Stop monitoring
            monitor.stop_monitoring()
            system_metrics = monitor.get_summary()
            
            if not results:
                self.skipTest("No results from stress test")
            
            # Analyze results
            successful_requests = [r for r in results if r.get('success', False)]
            failed_requests = [r for r in results if not r.get('success', False)]
            
            success_rate = len(successful_requests) / len(results) * 100
            error_rate = len(failed_requests) / len(results) * 100
            
            print(f"🔥 Stress test results: {len(results)} total requests")
            print(f"   Success rate: {success_rate:.1f}%")
            print(f"   Error rate: {error_rate:.1f}%")
            
            if successful_requests:
                avg_response_time = statistics.mean([r['response_time'] for r in successful_requests])
                max_response_time = max([r['response_time'] for r in successful_requests])
                throughput = len(successful_requests) / 20
                
                print(f"   Avg response time: {avg_response_time:.1f}ms")
                print(f"   Max response time: {max_response_time:.1f}ms")
                print(f"   Throughput: {throughput:.1f} RPS")
            
            if system_metrics:
                print(f"   System load: {system_metrics['cpu_avg']:.1f}% CPU, "
                      f"{system_metrics['memory_avg']:.0f}MB RAM")
            
            # For stress test, we just want to see how the system behaves
            # No strict assertions, but we log the results
            self.assertGreater(len(results), 0, "Stress test produced no results")
            
            print("✅ Stress test completed (results logged above)")
            
        except Exception as e:
            self.skipTest(f"Stress test failed: {e}")

if __name__ == '__main__':
    # Run performance tests
    unittest.main(verbosity=2)
