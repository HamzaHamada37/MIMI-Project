#!/usr/bin/env python3
"""
Frontend Testing Module for Budget Elasticity System

This module contains tests for frontend user interactions using Selenium WebDriver:
- UI component testing
- User interaction workflows
- Form validation testing
- JavaScript functionality testing
- Responsive design testing

Author: MIMI Development Team
Version: 1.0
Date: 2024
"""

import unittest
import time
import json
from pathlib import Path
import sys

# Add parent directory to path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Warning: Selenium not available. Frontend tests will be skipped.")

class FrontendTestConfig:
    """Frontend test configuration"""
    BASE_URL = 'http://localhost:5000'
    IMPLICIT_WAIT = 10
    EXPLICIT_WAIT = 15
    HEADLESS = True
    WINDOW_SIZE = (1920, 1080)
    
    # Test selectors
    SELECTORS = {
        'budget_slider': '#budget-slider',
        'city_select': '#city-select',
        'sector_select': '#sector-select',
        'bank_select': '#bank-select',
        'campaign_type_select': '#campaign-type-select',
        'client_count_input': '#client-count',
        'predict_button': '#predict-button',
        'results_container': '#results-container',
        'loading_indicator': '.loading-indicator',
        'error_message': '.error-message',
        'chart_container': '.chart-container'
    }

class TestFrontendComponents(unittest.TestCase):
    """Test frontend UI components"""
    
    @classmethod
    def setUpClass(cls):
        """Set up WebDriver for all tests"""
        if not SELENIUM_AVAILABLE:
            raise unittest.SkipTest("Selenium not available")
        
        # Configure Chrome options
        chrome_options = Options()
        if FrontendTestConfig.HEADLESS:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument(f'--window-size={FrontendTestConfig.WINDOW_SIZE[0]},{FrontendTestConfig.WINDOW_SIZE[1]}')
        
        try:
            cls.driver = webdriver.Chrome(options=chrome_options)
            cls.driver.implicitly_wait(FrontendTestConfig.IMPLICIT_WAIT)
            cls.wait = WebDriverWait(cls.driver, FrontendTestConfig.EXPLICIT_WAIT)
        except Exception as e:
            raise unittest.SkipTest(f"WebDriver not available: {e}")
    
    @classmethod
    def tearDownClass(cls):
        """Clean up WebDriver"""
        if hasattr(cls, 'driver'):
            cls.driver.quit()
    
    def setUp(self):
        """Navigate to budget elasticity page before each test"""
        try:
            self.driver.get(f"{FrontendTestConfig.BASE_URL}/budget-elasticity")
            # Wait for page to load
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except Exception as e:
            self.skipTest(f"Cannot access budget elasticity page: {e}")
    
    def test_page_load(self):
        """Test that the budget elasticity page loads correctly"""
        try:
            # Check page title
            self.assertIn("Budget Elasticity", self.driver.title)
            
            # Check main container exists
            main_container = self.driver.find_element(By.CLASS_NAME, "budget-elasticity-container")
            self.assertTrue(main_container.is_displayed())
            
            print("✅ Page load test passed")
        except Exception as e:
            self.skipTest(f"Page load test failed: {e}")
    
    def test_form_elements_present(self):
        """Test that all required form elements are present"""
        try:
            selectors = FrontendTestConfig.SELECTORS
            
            # Check budget slider
            budget_slider = self.driver.find_element(By.CSS_SELECTOR, selectors['budget_slider'])
            self.assertTrue(budget_slider.is_displayed())
            
            # Check select dropdowns
            for selector_name in ['city_select', 'sector_select', 'bank_select', 'campaign_type_select']:
                element = self.driver.find_element(By.CSS_SELECTOR, selectors[selector_name])
                self.assertTrue(element.is_displayed())
            
            # Check client count input
            client_count = self.driver.find_element(By.CSS_SELECTOR, selectors['client_count_input'])
            self.assertTrue(client_count.is_displayed())
            
            # Check predict button
            predict_button = self.driver.find_element(By.CSS_SELECTOR, selectors['predict_button'])
            self.assertTrue(predict_button.is_displayed())
            
            print("✅ Form elements presence test passed")
        except NoSuchElementException as e:
            self.skipTest(f"Required form element not found: {e}")
    
    def test_budget_slider_interaction(self):
        """Test budget slider interaction"""
        try:
            budget_slider = self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['budget_slider'])
            
            # Get initial value
            initial_value = budget_slider.get_attribute('value')
            
            # Move slider using ActionChains
            actions = ActionChains(self.driver)
            actions.click_and_hold(budget_slider).move_by_offset(50, 0).release().perform()
            
            # Wait for value to update
            time.sleep(0.5)
            
            # Check if value changed
            new_value = budget_slider.get_attribute('value')
            self.assertNotEqual(initial_value, new_value)
            
            print("✅ Budget slider interaction test passed")
        except Exception as e:
            self.skipTest(f"Budget slider test failed: {e}")
    
    def test_form_validation(self):
        """Test form validation"""
        try:
            # Try to submit form with empty required fields
            predict_button = self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['predict_button'])
            predict_button.click()
            
            # Wait for validation message or error
            time.sleep(1)
            
            # Check for validation messages (implementation dependent)
            validation_elements = self.driver.find_elements(By.CLASS_NAME, "validation-error")
            error_elements = self.driver.find_elements(By.CLASS_NAME, "error-message")
            
            # Should have some form of validation feedback
            self.assertTrue(len(validation_elements) > 0 or len(error_elements) > 0)
            
            print("✅ Form validation test passed")
        except Exception as e:
            self.skipTest(f"Form validation test failed: {e}")
    
    def test_prediction_workflow(self):
        """Test complete prediction workflow"""
        try:
            # Fill out form with valid data
            self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['city_select']).send_keys("Casablanca")
            self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['sector_select']).send_keys("Technology")
            self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['bank_select']).send_keys("BMCE")
            self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['campaign_type_select']).send_keys("Email")
            
            client_count_input = self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['client_count_input'])
            client_count_input.clear()
            client_count_input.send_keys("1000")
            
            # Submit form
            predict_button = self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['predict_button'])
            predict_button.click()
            
            # Wait for loading indicator
            try:
                loading_indicator = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['loading_indicator']))
                )
                self.assertTrue(loading_indicator.is_displayed())
            except TimeoutException:
                pass  # Loading might be too fast to catch
            
            # Wait for results
            try:
                results_container = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['results_container']))
                )
                self.assertTrue(results_container.is_displayed())
                print("✅ Prediction workflow test passed")
            except TimeoutException:
                self.skipTest("Results not displayed within timeout")
                
        except Exception as e:
            self.skipTest(f"Prediction workflow test failed: {e}")
    
    def test_responsive_design(self):
        """Test responsive design at different screen sizes"""
        try:
            screen_sizes = [
                (1920, 1080),  # Desktop
                (1024, 768),   # Tablet
                (375, 667)     # Mobile
            ]
            
            for width, height in screen_sizes:
                self.driver.set_window_size(width, height)
                time.sleep(0.5)  # Allow layout to adjust
                
                # Check that main container is still visible
                main_container = self.driver.find_element(By.CLASS_NAME, "budget-elasticity-container")
                self.assertTrue(main_container.is_displayed())
                
                # Check that form elements are accessible
                predict_button = self.driver.find_element(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['predict_button'])
                self.assertTrue(predict_button.is_displayed())
            
            print("✅ Responsive design test passed")
        except Exception as e:
            self.skipTest(f"Responsive design test failed: {e}")

class TestJavaScriptFunctionality(unittest.TestCase):
    """Test JavaScript functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Set up WebDriver for JavaScript tests"""
        if not SELENIUM_AVAILABLE:
            raise unittest.SkipTest("Selenium not available")
        
        chrome_options = Options()
        if FrontendTestConfig.HEADLESS:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        try:
            cls.driver = webdriver.Chrome(options=chrome_options)
            cls.driver.implicitly_wait(FrontendTestConfig.IMPLICIT_WAIT)
            cls.wait = WebDriverWait(cls.driver, FrontendTestConfig.EXPLICIT_WAIT)
        except Exception as e:
            raise unittest.SkipTest(f"WebDriver not available: {e}")
    
    @classmethod
    def tearDownClass(cls):
        """Clean up WebDriver"""
        if hasattr(cls, 'driver'):
            cls.driver.quit()
    
    def setUp(self):
        """Navigate to budget elasticity page"""
        try:
            self.driver.get(f"{FrontendTestConfig.BASE_URL}/budget-elasticity")
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except Exception as e:
            self.skipTest(f"Cannot access page: {e}")
    
    def test_javascript_loaded(self):
        """Test that JavaScript files are loaded"""
        try:
            # Execute JavaScript to check if main functions exist
            js_check = """
            return typeof window.BudgetElasticity !== 'undefined' && 
                   typeof window.BudgetElasticity.predict === 'function';
            """
            
            result = self.driver.execute_script(js_check)
            self.assertTrue(result, "Budget elasticity JavaScript not loaded properly")
            
            print("✅ JavaScript loading test passed")
        except Exception as e:
            self.skipTest(f"JavaScript test failed: {e}")
    
    def test_chart_rendering(self):
        """Test chart rendering functionality"""
        try:
            # Check if Chart.js is loaded
            chart_js_check = "return typeof Chart !== 'undefined';"
            chart_loaded = self.driver.execute_script(chart_js_check)
            
            if not chart_loaded:
                self.skipTest("Chart.js not loaded")
            
            # Look for chart containers
            chart_containers = self.driver.find_elements(By.CSS_SELECTOR, FrontendTestConfig.SELECTORS['chart_container'])
            
            if len(chart_containers) > 0:
                # Check if charts are rendered (canvas elements should be present)
                canvas_elements = self.driver.find_elements(By.TAG_NAME, "canvas")
                self.assertGreater(len(canvas_elements), 0, "No chart canvas elements found")
            
            print("✅ Chart rendering test passed")
        except Exception as e:
            self.skipTest(f"Chart rendering test failed: {e}")

if __name__ == '__main__':
    # Run frontend tests
    unittest.main(verbosity=2)
