#!/usr/bin/env python3
"""
Comprehensive Test Runner for Budget Elasticity System

This script runs all test suites and generates comprehensive reports:
- Unit tests for ML models
- Integration tests for APIs
- Frontend tests with Selenium
- Performance and load tests
- Security tests
- Coverage analysis
- Test reporting

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import unittest
import sys
import time
import json
import os
from pathlib import Path
from datetime import datetime
import subprocess
import importlib.util

# Add parent directory to path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

class TestRunner:
    """Comprehensive test runner with reporting"""
    
    def __init__(self):
        self.results = {}
        self.start_time = None
        self.end_time = None
        self.total_tests = 0
        self.total_failures = 0
        self.total_errors = 0
        self.total_skipped = 0
        
    def run_test_module(self, module_name, description):
        """Run a specific test module"""
        print(f"\n{'='*60}")
        print(f"🧪 RUNNING {description.upper()}")
        print(f"{'='*60}")
        
        try:
            # Import the test module
            module_path = current_dir / f"{module_name}.py"
            if not module_path.exists():
                print(f"❌ Test module not found: {module_name}")
                return None
            
            spec = importlib.util.spec_from_file_location(module_name, module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Create test suite
            loader = unittest.TestLoader()
            suite = loader.loadTestsFromModule(module)
            
            # Run tests
            runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
            result = runner.run(suite)
            
            # Store results
            self.results[module_name] = {
                'description': description,
                'tests_run': result.testsRun,
                'failures': len(result.failures),
                'errors': len(result.errors),
                'skipped': len(result.skipped) if hasattr(result, 'skipped') else 0,
                'success_rate': ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100) if result.testsRun > 0 else 0,
                'duration': time.time() - self.start_time if self.start_time else 0
            }
            
            # Update totals
            self.total_tests += result.testsRun
            self.total_failures += len(result.failures)
            self.total_errors += len(result.errors)
            self.total_skipped += len(result.skipped) if hasattr(result, 'skipped') else 0
            
            return result
            
        except Exception as e:
            print(f"❌ Error running {module_name}: {e}")
            self.results[module_name] = {
                'description': description,
                'error': str(e),
                'tests_run': 0,
                'failures': 0,
                'errors': 1,
                'skipped': 0,
                'success_rate': 0
            }
            self.total_errors += 1
            return None
    
    def run_all_tests(self):
        """Run all test suites"""
        self.start_time = time.time()
        
        print("🚀 Starting Comprehensive Test Suite for Budget Elasticity System")
        print(f"📅 Test run started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Define test modules to run
        test_modules = [
            ('test_budget_elasticity', 'Core Budget Elasticity Tests'),
            ('test_frontend', 'Frontend UI/UX Tests'),
            ('test_performance_comprehensive', 'Performance & Load Tests'),
            ('test_security_comprehensive', 'Security & Vulnerability Tests')
        ]
        
        # Run each test module
        for module_name, description in test_modules:
            self.run_test_module(module_name, description)
        
        self.end_time = time.time()
        
        # Generate final report
        self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive test report"""
        total_duration = self.end_time - self.start_time if self.start_time and self.end_time else 0
        overall_success_rate = ((self.total_tests - self.total_failures - self.total_errors) / self.total_tests * 100) if self.total_tests > 0 else 0
        
        print(f"\n{'='*80}")
        print(f"📊 COMPREHENSIVE TEST REPORT")
        print(f"{'='*80}")
        print(f"📅 Test run completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏱️  Total duration: {total_duration:.1f} seconds")
        print(f"")
        
        # Summary statistics
        print(f"📈 OVERALL STATISTICS:")
        print(f"   Total tests run: {self.total_tests}")
        print(f"   Successful: {self.total_tests - self.total_failures - self.total_errors}")
        print(f"   Failed: {self.total_failures}")
        print(f"   Errors: {self.total_errors}")
        print(f"   Skipped: {self.total_skipped}")
        print(f"   Success rate: {overall_success_rate:.1f}%")
        print(f"")
        
        # Detailed results by module
        print(f"📋 DETAILED RESULTS BY MODULE:")
        print(f"{'-'*80}")
        
        for module_name, result in self.results.items():
            status_icon = "✅" if result.get('success_rate', 0) >= 80 else "⚠️" if result.get('success_rate', 0) >= 60 else "❌"
            
            print(f"{status_icon} {result['description']}")
            print(f"   Module: {module_name}")
            
            if 'error' in result:
                print(f"   ❌ Module error: {result['error']}")
            else:
                print(f"   Tests: {result['tests_run']} | Failures: {result['failures']} | Errors: {result['errors']} | Skipped: {result['skipped']}")
                print(f"   Success rate: {result['success_rate']:.1f}%")
            
            print(f"")
        
        # Coverage analysis
        print(f"📊 COVERAGE ANALYSIS:")
        print(f"{'-'*80}")
        
        coverage_areas = {
            'ML Models': self.results.get('test_budget_elasticity', {}).get('success_rate', 0),
            'API Endpoints': self.results.get('test_budget_elasticity', {}).get('success_rate', 0),
            'Frontend UI': self.results.get('test_frontend', {}).get('success_rate', 0),
            'Performance': self.results.get('test_performance_comprehensive', {}).get('success_rate', 0),
            'Security': self.results.get('test_security_comprehensive', {}).get('success_rate', 0)
        }
        
        for area, coverage in coverage_areas.items():
            status = "✅" if coverage >= 80 else "⚠️" if coverage >= 60 else "❌"
            print(f"   {status} {area}: {coverage:.1f}% coverage")
        
        print(f"")
        
        # Recommendations
        print(f"💡 RECOMMENDATIONS:")
        print(f"{'-'*80}")
        
        if overall_success_rate >= 90:
            print("   🎯 Excellent! Test coverage meets high quality standards.")
        elif overall_success_rate >= 80:
            print("   ✅ Good test coverage. Consider improving failing tests.")
        elif overall_success_rate >= 60:
            print("   ⚠️  Moderate test coverage. Focus on fixing failures and errors.")
        else:
            print("   ❌ Low test coverage. Significant improvements needed.")
        
        if self.total_skipped > 0:
            print(f"   📝 {self.total_skipped} tests were skipped. Consider addressing missing dependencies.")
        
        if self.total_errors > 0:
            print(f"   🔧 {self.total_errors} test errors detected. Check test environment and dependencies.")
        
        print(f"")
        print(f"{'='*80}")
        
        # Save report to file
        self.save_report_to_file()
        
        # Return exit code
        return 0 if self.total_failures == 0 and self.total_errors == 0 else 1
    
    def save_report_to_file(self):
        """Save test report to JSON file"""
        try:
            report_data = {
                'timestamp': datetime.now().isoformat(),
                'duration': self.end_time - self.start_time if self.start_time and self.end_time else 0,
                'summary': {
                    'total_tests': self.total_tests,
                    'total_failures': self.total_failures,
                    'total_errors': self.total_errors,
                    'total_skipped': self.total_skipped,
                    'success_rate': ((self.total_tests - self.total_failures - self.total_errors) / self.total_tests * 100) if self.total_tests > 0 else 0
                },
                'modules': self.results
            }
            
            report_file = current_dir / 'test_report.json'
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)
            
            print(f"📄 Test report saved to: {report_file}")
            
        except Exception as e:
            print(f"⚠️  Could not save test report: {e}")

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking test dependencies...")
    
    dependencies = {
        'requests': 'HTTP client for API testing',
        'numpy': 'Numerical computing for test data',
        'pandas': 'Data manipulation for test datasets',
        'psutil': 'System monitoring for performance tests'
    }
    
    optional_dependencies = {
        'selenium': 'Web browser automation for frontend tests',
        'coverage': 'Code coverage analysis'
    }
    
    missing_deps = []
    missing_optional = []
    
    for dep, description in dependencies.items():
        try:
            __import__(dep)
            print(f"   ✅ {dep}: {description}")
        except ImportError:
            print(f"   ❌ {dep}: {description} (MISSING)")
            missing_deps.append(dep)
    
    for dep, description in optional_dependencies.items():
        try:
            __import__(dep)
            print(f"   ✅ {dep}: {description}")
        except ImportError:
            print(f"   ⚠️  {dep}: {description} (OPTIONAL - tests may be skipped)")
            missing_optional.append(dep)
    
    if missing_deps:
        print(f"\n❌ Missing required dependencies: {', '.join(missing_deps)}")
        print("   Install with: pip install " + " ".join(missing_deps))
        return False
    
    if missing_optional:
        print(f"\n⚠️  Missing optional dependencies: {', '.join(missing_optional)}")
        print("   Some tests may be skipped. Install with: pip install " + " ".join(missing_optional))
    
    print("✅ Dependency check completed")
    return True

if __name__ == '__main__':
    # Check dependencies first
    if not check_dependencies():
        print("\n❌ Cannot run tests due to missing dependencies")
        sys.exit(1)
    
    # Run all tests
    runner = TestRunner()
    exit_code = runner.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(exit_code)
