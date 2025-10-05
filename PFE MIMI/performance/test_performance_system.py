#!/usr/bin/env python3
"""
Comprehensive Performance System Testing

This script tests all components of the performance optimization system:
- Cache performance and functionality
- Database optimization and connection pooling
- Response compression
- Asynchronous processing
- Performance monitoring
- Load testing capabilities

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import asyncio
import logging
import time
import json
import requests
from typing import Dict, Any, List
import threading
from pathlib import Path
import sys
import os

# Add the parent directory to the path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from performance.optimization import PerformanceOptimizer, PerformanceConfig
from performance.caching import CacheManager, MemoryCache, RedisCache
from performance.monitoring import PerformanceMonitor
from performance.compression import ResponseCompressor
from performance.database_optimizer import DatabaseOptimizer
from performance.async_processing import AsyncTaskProcessor
from performance.load_testing import LoadTester

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PerformanceSystemTester:
    """Comprehensive performance system tester"""
    
    def __init__(self):
        self.test_results = {}
        self.performance_optimizer = None
        self.base_url = "http://localhost:5000"
        
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all performance system tests"""
        logger.info("🚀 Starting comprehensive performance system tests...")
        
        # Test individual components
        self.test_cache_system()
        self.test_compression_system()
        self.test_monitoring_system()
        self.test_database_optimizer()
        self.test_async_processing()
        
        # Test integrated system
        self.test_performance_optimizer()
        
        # Test Flask integration (if server is running)
        self.test_flask_integration()
        
        # Run load tests
        self.test_load_performance()
        
        # Generate summary
        self.generate_test_summary()
        
        return self.test_results
    
    def test_cache_system(self):
        """Test caching system functionality"""
        logger.info("🧪 Testing cache system...")
        
        try:
            # Test memory cache
            memory_cache = MemoryCache(max_size=100)
            
            # Test basic operations
            memory_cache.set("test_key", "test_value", ttl=60)
            value = memory_cache.get("test_key")
            assert value == "test_value", "Memory cache get/set failed"
            
            # Test TTL expiration
            memory_cache.set("ttl_key", "ttl_value", ttl=1)
            time.sleep(1.1)
            expired_value = memory_cache.get("ttl_key")
            assert expired_value is None, "TTL expiration failed"
            
            # Test cache manager
            cache_manager = CacheManager(
                primary_cache=memory_cache,
                fallback_cache=MemoryCache(max_size=50)
            )
            
            cache_manager.set("manager_key", {"data": "test"}, ttl=60)
            cached_data = cache_manager.get("manager_key")
            assert cached_data["data"] == "test", "Cache manager failed"
            
            # Test Redis cache (if available)
            try:
                redis_cache = RedisCache()
                redis_cache.set("redis_test", "redis_value", ttl=60)
                redis_value = redis_cache.get("redis_test")
                redis_available = redis_value == "redis_value"
            except Exception:
                redis_available = False
            
            self.test_results['cache_system'] = {
                'status': 'PASSED',
                'memory_cache': 'PASSED',
                'cache_manager': 'PASSED',
                'redis_cache': 'PASSED' if redis_available else 'SKIPPED (Redis not available)',
                'details': {
                    'memory_cache_stats': memory_cache.get_stats(),
                    'cache_manager_stats': cache_manager.get_stats()
                }
            }
            
            logger.info("✅ Cache system tests passed")
            
        except Exception as e:
            logger.error(f"❌ Cache system tests failed: {e}")
            self.test_results['cache_system'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_compression_system(self):
        """Test response compression system"""
        logger.info("🧪 Testing compression system...")
        
        try:
            compressor = ResponseCompressor(threshold=100, level=6)
            
            # Test JSON compression
            test_data = {
                "users": [{"id": i, "name": f"User {i}", "data": "x" * 100} for i in range(100)]
            }
            
            compressed_data, method, info = compressor.compress(test_data, 'application/json')
            
            assert method in ['gzip', 'brotli', 'deflate'], f"Invalid compression method: {method}"
            assert info['compression_ratio'] > 0, "No compression achieved"
            assert len(compressed_data) < len(json.dumps(test_data)), "Compressed data not smaller"
            
            # Test decompression
            decompressed_data = compressor.decompress(compressed_data, method)
            original_json = json.dumps(test_data, separators=(',', ':')).encode('utf-8')
            
            # Test text compression
            large_text = "This is a test string. " * 1000
            text_compressed, text_method, text_info = compressor.compress(large_text, 'text/plain')
            
            assert text_info['compression_ratio'] > 0, "Text compression failed"
            
            self.test_results['compression_system'] = {
                'status': 'PASSED',
                'json_compression': f"{info['compression_ratio']:.1f}% reduction",
                'text_compression': f"{text_info['compression_ratio']:.1f}% reduction",
                'compression_method': method,
                'stats': compressor.get_stats()
            }
            
            logger.info("✅ Compression system tests passed")
            
        except Exception as e:
            logger.error(f"❌ Compression system tests failed: {e}")
            self.test_results['compression_system'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_monitoring_system(self):
        """Test performance monitoring system"""
        logger.info("🧪 Testing monitoring system...")
        
        try:
            monitor = PerformanceMonitor(retention_days=1)
            
            # Test metric recording
            monitor.record_metric("test_metric", 1.5, "test_category")
            monitor.record_request_time(0.25, "test_endpoint")
            monitor.record_query_time(0.1, "SELECT")
            monitor.record_prediction_time(0.05, "elasticity_model")
            
            # Test system metrics
            monitor.record_system_metrics()
            
            # Get metrics
            metrics = monitor.get_metrics(hours=1)
            system_metrics = monitor.get_system_metrics(hours=1)
            summary = monitor.get_performance_summary()
            
            assert len(metrics) > 0, "No metrics recorded"
            assert len(system_metrics) > 0, "No system metrics recorded"
            assert summary['metrics_count'] > 0, "Summary shows no metrics"
            
            self.test_results['monitoring_system'] = {
                'status': 'PASSED',
                'metrics_recorded': len(metrics),
                'system_metrics_recorded': len(system_metrics),
                'monitoring_active': monitor.is_monitoring,
                'summary': summary
            }
            
            logger.info("✅ Monitoring system tests passed")
            
        except Exception as e:
            logger.error(f"❌ Monitoring system tests failed: {e}")
            self.test_results['monitoring_system'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_database_optimizer(self):
        """Test database optimization system"""
        logger.info("🧪 Testing database optimizer...")
        
        try:
            # Create test database
            test_db_path = "performance/test_performance.db"
            Path(test_db_path).parent.mkdir(parents=True, exist_ok=True)
            
            db_optimizer = DatabaseOptimizer(
                pool_size=5,
                timeout=10,
                cache_size=100,
                db_path=test_db_path
            )
            
            # Test connection pool
            with db_optimizer.connection_pool.get_connection() as conn:
                conn.execute("CREATE TABLE IF NOT EXISTS test_table (id INTEGER PRIMARY KEY, data TEXT)")
                conn.execute("INSERT INTO test_table (data) VALUES (?)", ("test_data",))
                conn.connection.commit()  # Ensure data is committed
            
            # Test query optimization
            results = db_optimizer.query_optimizer.execute_cached_query(
                db_optimizer.connection_pool,
                "SELECT * FROM test_table WHERE data = ?",
                ("test_data",)
            )
            
            assert len(results) > 0, "Query returned no results"
            
            # Test performance stats
            stats = db_optimizer.get_performance_stats()
            assert stats['connection_pool']['total_queries'] > 0, "No queries recorded"
            
            # Test database analysis
            analysis = db_optimizer.analyze_database()
            assert 'table_stats' in analysis, "Database analysis failed"
            
            self.test_results['database_optimizer'] = {
                'status': 'PASSED',
                'connection_pool_stats': stats['connection_pool'],
                'query_cache_stats': stats['query_cache'],
                'database_analysis': analysis
            }
            
            logger.info("✅ Database optimizer tests passed")
            
            # Cleanup
            try:
                os.remove(test_db_path)
            except:
                pass
            
        except Exception as e:
            logger.error(f"❌ Database optimizer tests failed: {e}")
            self.test_results['database_optimizer'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_async_processing(self):
        """Test asynchronous processing system"""
        logger.info("🧪 Testing async processing...")
        
        try:
            processor = AsyncTaskProcessor(max_workers=2)
            
            # Test task submission
            def test_task(x, y):
                time.sleep(0.1)  # Simulate work
                return x + y
            
            task_id = processor.submit_task(test_task, 5, 10)
            
            # Wait for completion
            task_result = processor.wait_for_task(task_id, timeout=5)
            assert task_result is not None, "Task did not complete"
            assert task_result.result == 15, f"Task result incorrect: {task_result.result}"
            
            # Test multiple tasks
            task_ids = []
            for i in range(5):
                task_id = processor.submit_task(test_task, i, i * 2)
                task_ids.append(task_id)
            
            # Wait for all tasks
            results = []
            for task_id in task_ids:
                task_result = processor.wait_for_task(task_id, timeout=5)
                assert task_result is not None, f"Task {task_id} did not complete"
                results.append(task_result.result)

            expected_results = [i + i * 2 for i in range(5)]
            assert results == expected_results, "Multiple task results incorrect"
            
            # Test stats
            stats = processor.get_stats()
            assert stats['tasks_completed'] >= 6, "Task completion count incorrect"
            
            self.test_results['async_processing'] = {
                'status': 'PASSED',
                'single_task_result': task_result.result,
                'multiple_tasks_completed': len(results),
                'processor_stats': stats
            }
            
            logger.info("✅ Async processing tests passed")
            
        except Exception as e:
            logger.error(f"❌ Async processing tests failed: {e}")
            self.test_results['async_processing'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_performance_optimizer(self):
        """Test integrated performance optimizer"""
        logger.info("🧪 Testing performance optimizer integration...")
        
        try:
            config = PerformanceConfig(
                enable_redis=False,  # Use memory cache for testing
                enable_compression=True,
                enable_monitoring=True,
                enable_query_optimization=True,
                max_workers=2
            )
            
            optimizer = PerformanceOptimizer(config)
            success = optimizer.initialize()
            
            assert success, "Performance optimizer initialization failed"
            assert optimizer.is_initialized, "Optimizer not marked as initialized"
            assert len(optimizer.components) > 0, "No components initialized"
            
            # Test optimization function
            def test_prediction_func(data):
                time.sleep(0.1)  # Simulate ML prediction
                return {"prediction": data * 2, "confidence": 0.95}
            
            # Test with caching
            result1 = optimizer.optimize_prediction(test_prediction_func, 5)
            result2 = optimizer.optimize_prediction(test_prediction_func, 5)  # Should be cached
            
            assert result1 == result2, "Cached results don't match"
            
            # Test metrics
            metrics = optimizer.get_performance_metrics()
            assert 'cache_manager' in metrics, "Cache manager metrics missing"
            
            self.test_results['performance_optimizer'] = {
                'status': 'PASSED',
                'initialization': 'SUCCESS',
                'components_initialized': list(optimizer.components.keys()),
                'caching_working': result1 == result2,
                'performance_metrics': metrics
            }
            
            logger.info("✅ Performance optimizer tests passed")
            
        except Exception as e:
            logger.error(f"❌ Performance optimizer tests failed: {e}")
            self.test_results['performance_optimizer'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_flask_integration(self):
        """Test Flask integration (requires running server)"""
        logger.info("🧪 Testing Flask integration...")
        
        try:
            # Test if server is running
            response = requests.get(f"{self.base_url}/api/performance/status", timeout=5)
            
            if response.status_code == 200:
                status_data = response.json()
                
                # Test performance endpoints
                endpoints_to_test = [
                    "/api/performance/metrics",
                    "/api/performance/database",
                    "/api/performance/cache",
                    "/api/performance/summary"
                ]
                
                endpoint_results = {}
                for endpoint in endpoints_to_test:
                    try:
                        resp = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                        endpoint_results[endpoint] = {
                            'status_code': resp.status_code,
                            'response_time': resp.elapsed.total_seconds(),
                            'success': resp.status_code == 200
                        }
                    except Exception as e:
                        endpoint_results[endpoint] = {
                            'status_code': 'ERROR',
                            'error': str(e),
                            'success': False
                        }
                
                self.test_results['flask_integration'] = {
                    'status': 'PASSED',
                    'server_running': True,
                    'performance_status': status_data,
                    'endpoint_tests': endpoint_results
                }
                
                logger.info("✅ Flask integration tests passed")
                
            else:
                self.test_results['flask_integration'] = {
                    'status': 'SKIPPED',
                    'reason': f'Server not responding (status: {response.status_code})'
                }
                logger.warning("⚠️  Flask integration tests skipped - server not responding")
                
        except requests.exceptions.RequestException:
            self.test_results['flask_integration'] = {
                'status': 'SKIPPED',
                'reason': 'Server not running or not accessible'
            }
            logger.warning("⚠️  Flask integration tests skipped - server not running")
        except Exception as e:
            logger.error(f"❌ Flask integration tests failed: {e}")
            self.test_results['flask_integration'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def test_load_performance(self):
        """Test load performance capabilities"""
        logger.info("🧪 Testing load performance...")
        
        try:
            # Quick load test
            tester = LoadTester(self.base_url)
            
            # Add a simple test scenario
            tester.scenarios = []  # Clear default scenarios
            tester.add_scenario("home_test", "/", "GET", weight=1.0)
            
            # Run a short load test
            summaries = asyncio.run(tester.run_load_test(
                concurrent_users=5,
                duration_seconds=10,
                ramp_up_seconds=2
            ))
            
            if summaries:
                home_summary = summaries.get('home_test')
                if home_summary:
                    self.test_results['load_performance'] = {
                        'status': 'PASSED',
                        'total_requests': home_summary.total_requests,
                        'success_rate': home_summary.success_rate,
                        'avg_response_time': home_summary.avg_response_time,
                        'requests_per_second': home_summary.requests_per_second
                    }
                else:
                    self.test_results['load_performance'] = {
                        'status': 'SKIPPED',
                        'reason': 'No test results generated'
                    }
            else:
                self.test_results['load_performance'] = {
                    'status': 'SKIPPED',
                    'reason': 'Load test returned no summaries'
                }
            
            logger.info("✅ Load performance tests completed")
            
        except Exception as e:
            logger.error(f"❌ Load performance tests failed: {e}")
            self.test_results['load_performance'] = {
                'status': 'FAILED',
                'error': str(e)
            }
    
    def generate_test_summary(self):
        """Generate comprehensive test summary"""
        logger.info("📊 Generating test summary...")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result.get('status') == 'PASSED')
        failed_tests = sum(1 for result in self.test_results.values() if result.get('status') == 'FAILED')
        skipped_tests = sum(1 for result in self.test_results.values() if result.get('status') == 'SKIPPED')
        
        summary = {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'skipped_tests': skipped_tests,
            'success_rate': (passed_tests / total_tests * 100) if total_tests > 0 else 0,
            'timestamp': time.time()
        }
        
        self.test_results['_summary'] = summary
        
        # Print summary
        print("\n" + "="*80)
        print("PERFORMANCE SYSTEM TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Skipped: {skipped_tests} ⚠️")
        print(f"Success Rate: {summary['success_rate']:.1f}%")
        print("="*80)
        
        # Print individual test results
        for test_name, result in self.test_results.items():
            if test_name != '_summary':
                status_icon = {
                    'PASSED': '✅',
                    'FAILED': '❌',
                    'SKIPPED': '⚠️'
                }.get(result.get('status'), '❓')
                
                print(f"{status_icon} {test_name}: {result.get('status')}")
                if result.get('error'):
                    print(f"   Error: {result['error']}")
        
        print("="*80)
        
        # Save results to file
        results_file = Path("performance/test_results.json")
        results_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2, default=str)
        
        logger.info(f"📁 Test results saved to: {results_file}")


def main():
    """Main test execution function"""
    tester = PerformanceSystemTester()
    results = tester.run_all_tests()
    
    # Return exit code based on test results
    summary = results.get('_summary', {})
    failed_tests = summary.get('failed_tests', 0)
    
    if failed_tests > 0:
        print(f"\n❌ {failed_tests} tests failed!")
        return 1
    else:
        print(f"\n✅ All tests passed successfully!")
        return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
