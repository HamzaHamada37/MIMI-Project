# 🧪 User Acceptance Testing Framework for MIMI Budget Elasticity

import os
import sys
import json
import time
import logging
import requests
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class UserAcceptanceTest:
    """User Acceptance Testing framework for Budget Elasticity feature"""
    
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.setup_logging()
        self.setup_driver()
        self.test_results = {
            'timestamp': datetime.now().isoformat(),
            'tests': [],
            'summary': {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'skipped': 0
            },
            'user_feedback': []
        }
        
    def setup_logging(self):
        """Configure UAT logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - UAT - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('user_acceptance_test.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self):
        """Set up Selenium WebDriver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--window-size=1920,1080')
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.wait = WebDriverWait(self.driver, 10)
            
        except Exception as e:
            self.logger.error(f"Failed to setup WebDriver: {e}")
            self.driver = None
    
    def log_test_result(self, test_name, status, details=None, duration=None):
        """Log test result"""
        result = {
            'test_name': test_name,
            'status': status,
            'details': details,
            'duration': duration,
            'timestamp': datetime.now().isoformat()
        }
        
        self.test_results['tests'].append(result)
        self.test_results['summary']['total'] += 1
        
        if status == 'PASS':
            self.test_results['summary']['passed'] += 1
            self.logger.info(f"✅ {test_name}")
        elif status == 'FAIL':
            self.test_results['summary']['failed'] += 1
            self.logger.error(f"❌ {test_name}: {details}")
        else:
            self.test_results['summary']['skipped'] += 1
            self.logger.warning(f"⏭️ {test_name}: {details}")
    
    def test_application_accessibility(self):
        """Test application accessibility and loading"""
        test_name = "Application Accessibility"
        start_time = time.time()
        
        try:
            if not self.driver:
                self.log_test_result(test_name, "SKIP", "WebDriver not available")
                return False
            
            # Navigate to home page
            self.driver.get(self.base_url)
            
            # Check if page loads
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Check for MIMI logo/title
            title_element = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "nav-logo")))
            
            if "MIMI" in title_element.text:
                duration = time.time() - start_time
                self.log_test_result(test_name, "PASS", f"Application loaded successfully", duration)
                return True
            else:
                self.log_test_result(test_name, "FAIL", "MIMI branding not found")
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def test_navigation_functionality(self):
        """Test navigation menu functionality"""
        test_name = "Navigation Functionality"
        start_time = time.time()
        
        try:
            if not self.driver:
                self.log_test_result(test_name, "SKIP", "WebDriver not available")
                return False
            
            # Test Budget Analytics dropdown
            budget_analytics = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Budget Analytics')]"))
            )
            budget_analytics.click()
            
            # Check if dropdown menu appears
            dropdown_menu = self.wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "dropdown-menu"))
            )
            
            # Check for Elasticity Analysis link
            elasticity_link = dropdown_menu.find_element(By.XPATH, ".//a[contains(text(), 'Elasticity Analysis')]")
            
            if elasticity_link.is_displayed():
                duration = time.time() - start_time
                self.log_test_result(test_name, "PASS", "Navigation menu working correctly", duration)
                return True
            else:
                self.log_test_result(test_name, "FAIL", "Dropdown menu items not visible")
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def test_budget_elasticity_page_load(self):
        """Test Budget Elasticity page loading"""
        test_name = "Budget Elasticity Page Load"
        start_time = time.time()
        
        try:
            if not self.driver:
                self.log_test_result(test_name, "SKIP", "WebDriver not available")
                return False
            
            # Navigate to Budget Elasticity page
            self.driver.get(f"{self.base_url}/budget-elasticity")
            
            # Check for key page elements
            elements_to_check = [
                ("control-panel", "Control Panel"),
                ("budget-slider", "Budget Slider"),
                ("predict-btn", "Predict Button"),
                ("kpi-grid", "KPI Cards"),
                ("charts-container", "Charts Container")
            ]
            
            missing_elements = []
            for class_name, element_name in elements_to_check:
                try:
                    self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, class_name)))
                except TimeoutException:
                    missing_elements.append(element_name)
            
            if not missing_elements:
                duration = time.time() - start_time
                self.log_test_result(test_name, "PASS", "All page elements loaded successfully", duration)
                return True
            else:
                self.log_test_result(test_name, "FAIL", f"Missing elements: {', '.join(missing_elements)}")
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def test_prediction_workflow(self):
        """Test complete prediction workflow"""
        test_name = "Prediction Workflow"
        start_time = time.time()
        
        try:
            if not self.driver:
                self.log_test_result(test_name, "SKIP", "WebDriver not available")
                return False
            
            # Ensure we're on the budget elasticity page
            self.driver.get(f"{self.base_url}/budget-elasticity")
            
            # Fill in form parameters
            city_select = self.wait.until(EC.element_to_be_clickable((By.ID, "city")))
            city_select.click()
            city_option = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//option[@value='Casablanca']")))
            city_option.click()
            
            # Set budget slider
            budget_slider = self.driver.find_element(By.ID, "budget-slider")
            self.driver.execute_script("arguments[0].value = 15000; arguments[0].dispatchEvent(new Event('input'));", budget_slider)
            
            # Click predict button
            predict_btn = self.wait.until(EC.element_to_be_clickable((By.ID, "predict-btn")))
            predict_btn.click()
            
            # Wait for results
            self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "kpi-card")))
            
            # Check if KPI values are populated
            kpi_cards = self.driver.find_elements(By.CLASS_NAME, "kpi-value")
            
            if len(kpi_cards) >= 4:  # Response Rate, Revenue, ROI, Confidence
                duration = time.time() - start_time
                self.log_test_result(test_name, "PASS", "Prediction workflow completed successfully", duration)
                return True
            else:
                self.log_test_result(test_name, "FAIL", "KPI values not populated")
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def test_api_endpoints(self):
        """Test API endpoints functionality"""
        test_name = "API Endpoints"
        start_time = time.time()
        
        try:
            # Test health endpoint
            health_response = requests.get(f"{self.base_url}/api/health", timeout=10)
            
            if health_response.status_code != 200:
                self.log_test_result(test_name, "FAIL", f"Health endpoint returned {health_response.status_code}")
                return False
            
            # Test prediction endpoint
            prediction_data = {
                "city": "Casablanca",
                "sector": "Technology",
                "bank": "BMCE",
                "campaign_type": "Email",
                "budget_allocated": 15000.0,
                "client_count": 1000
            }
            
            prediction_response = requests.post(
                f"{self.base_url}/api/predict-elasticity",
                json=prediction_data,
                timeout=30
            )
            
            if prediction_response.status_code == 200:
                result = prediction_response.json()
                if result.get('success') and 'data' in result:
                    duration = time.time() - start_time
                    self.log_test_result(test_name, "PASS", "API endpoints working correctly", duration)
                    return True
                else:
                    self.log_test_result(test_name, "FAIL", "Invalid API response format")
                    return False
            else:
                self.log_test_result(test_name, "FAIL", f"Prediction API returned {prediction_response.status_code}")
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def test_responsive_design(self):
        """Test responsive design on different screen sizes"""
        test_name = "Responsive Design"
        start_time = time.time()
        
        try:
            if not self.driver:
                self.log_test_result(test_name, "SKIP", "WebDriver not available")
                return False
            
            # Test different screen sizes
            screen_sizes = [
                (1920, 1080, "Desktop"),
                (768, 1024, "Tablet"),
                (375, 667, "Mobile")
            ]
            
            responsive_issues = []
            
            for width, height, device in screen_sizes:
                self.driver.set_window_size(width, height)
                self.driver.get(f"{self.base_url}/budget-elasticity")
                
                # Check if main elements are visible
                try:
                    control_panel = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "control-panel")))
                    if not control_panel.is_displayed():
                        responsive_issues.append(f"{device}: Control panel not visible")
                except TimeoutException:
                    responsive_issues.append(f"{device}: Control panel not found")
            
            if not responsive_issues:
                duration = time.time() - start_time
                self.log_test_result(test_name, "PASS", "Responsive design working correctly", duration)
                return True
            else:
                self.log_test_result(test_name, "FAIL", f"Responsive issues: {'; '.join(responsive_issues)}")
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def test_performance_benchmarks(self):
        """Test performance benchmarks"""
        test_name = "Performance Benchmarks"
        start_time = time.time()
        
        try:
            # Test page load time
            page_start = time.time()
            response = requests.get(f"{self.base_url}/budget-elasticity", timeout=30)
            page_load_time = (time.time() - page_start) * 1000  # milliseconds
            
            # Test API response time
            api_start = time.time()
            prediction_data = {
                "city": "Casablanca",
                "sector": "Technology",
                "bank": "BMCE",
                "campaign_type": "Email",
                "budget_allocated": 10000.0,
                "client_count": 1000
            }
            
            api_response = requests.post(
                f"{self.base_url}/api/predict-elasticity",
                json=prediction_data,
                timeout=30
            )
            api_response_time = (time.time() - api_start) * 1000  # milliseconds
            
            # Check performance thresholds
            performance_issues = []
            
            if page_load_time > 3000:  # 3 seconds
                performance_issues.append(f"Page load time too slow: {page_load_time:.0f}ms")
            
            if api_response_time > 2000:  # 2 seconds
                performance_issues.append(f"API response time too slow: {api_response_time:.0f}ms")
            
            if not performance_issues:
                duration = time.time() - start_time
                details = f"Page: {page_load_time:.0f}ms, API: {api_response_time:.0f}ms"
                self.log_test_result(test_name, "PASS", details, duration)
                return True
            else:
                self.log_test_result(test_name, "FAIL", '; '.join(performance_issues))
                return False
                
        except Exception as e:
            duration = time.time() - start_time
            self.log_test_result(test_name, "FAIL", str(e), duration)
            return False
    
    def collect_user_feedback(self):
        """Collect simulated user feedback"""
        feedback_scenarios = [
            {
                'user_type': 'Marketing Manager',
                'scenario': 'Budget planning for Q1 campaign',
                'rating': 4,
                'comments': 'Easy to use interface, predictions seem accurate. Would like more export options.',
                'suggestions': ['Add PDF export', 'Include seasonal adjustments', 'More chart customization']
            },
            {
                'user_type': 'Data Analyst',
                'scenario': 'ROI optimization analysis',
                'rating': 5,
                'comments': 'Excellent tool for budget optimization. Charts are very helpful.',
                'suggestions': ['API documentation could be clearer', 'Add batch processing']
            },
            {
                'user_type': 'Campaign Coordinator',
                'scenario': 'Multi-channel campaign planning',
                'rating': 4,
                'comments': 'Good for comparing different scenarios. Tutorial was helpful.',
                'suggestions': ['Mobile app would be great', 'Integration with existing tools']
            }
        ]
        
        self.test_results['user_feedback'] = feedback_scenarios
        self.logger.info(f"📝 Collected feedback from {len(feedback_scenarios)} user scenarios")
    
    def generate_uat_report(self):
        """Generate comprehensive UAT report"""
        # Calculate success rate
        total_tests = self.test_results['summary']['total']
        passed_tests = self.test_results['summary']['passed']
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Add summary statistics
        self.test_results['summary']['success_rate'] = round(success_rate, 1)
        self.test_results['summary']['total_duration'] = sum(
            test.get('duration', 0) for test in self.test_results['tests'] if test.get('duration')
        )
        
        # Determine overall status
        if success_rate >= 90:
            self.test_results['overall_status'] = 'EXCELLENT'
        elif success_rate >= 80:
            self.test_results['overall_status'] = 'GOOD'
        elif success_rate >= 70:
            self.test_results['overall_status'] = 'ACCEPTABLE'
        else:
            self.test_results['overall_status'] = 'NEEDS_IMPROVEMENT'
        
        # Save report
        with open('user_acceptance_test_report.json', 'w') as f:
            json.dump(self.test_results, f, indent=2)
        
        return self.test_results
    
    def run_all_tests(self):
        """Run complete UAT suite"""
        self.logger.info("🧪 Starting User Acceptance Testing")
        
        test_suite = [
            self.test_application_accessibility,
            self.test_navigation_functionality,
            self.test_budget_elasticity_page_load,
            self.test_prediction_workflow,
            self.test_api_endpoints,
            self.test_responsive_design,
            self.test_performance_benchmarks
        ]
        
        for test in test_suite:
            try:
                test()
            except Exception as e:
                self.logger.error(f"Unexpected error in {test.__name__}: {e}")
        
        # Collect user feedback
        self.collect_user_feedback()
        
        # Generate report
        report = self.generate_uat_report()
        
        # Log summary
        self.logger.info(f"🧪 UAT completed")
        self.logger.info(f"📊 Success Rate: {report['summary']['success_rate']}%")
        self.logger.info(f"✅ Passed: {report['summary']['passed']}")
        self.logger.info(f"❌ Failed: {report['summary']['failed']}")
        self.logger.info(f"⏭️ Skipped: {report['summary']['skipped']}")
        self.logger.info(f"🎯 Overall Status: {report['overall_status']}")
        
        return report
    
    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='MIMI Budget Elasticity UAT')
    parser.add_argument('--url', default='http://localhost:5000', help='Base URL for testing')
    parser.add_argument('--headless', action='store_true', help='Run tests in headless mode')
    
    args = parser.parse_args()
    
    uat = UserAcceptanceTest(args.url)
    
    try:
        report = uat.run_all_tests()
        
        # Exit with appropriate code
        if report['overall_status'] in ['EXCELLENT', 'GOOD']:
            sys.exit(0)
        else:
            sys.exit(1)
            
    finally:
        uat.cleanup()
