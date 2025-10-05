# 🔒 Security Hardening and Vulnerability Assessment for MIMI Budget Elasticity

import os
import sys
import subprocess
import logging
import json
import hashlib
import secrets
import re
from pathlib import Path
from datetime import datetime
import sqlite3
import requests
from urllib.parse import urlparse

class SecurityHardening:
    """Security hardening and vulnerability assessment manager"""
    
    def __init__(self):
        self.setup_logging()
        self.base_path = Path(__file__).parent.parent
        self.security_report = {
            'timestamp': datetime.now().isoformat(),
            'checks': [],
            'vulnerabilities': [],
            'recommendations': [],
            'score': 0
        }
        
    def setup_logging(self):
        """Configure security logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - SECURITY - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('security_audit.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_check(self, check_name, status, details=None, severity='INFO'):
        """Log security check result"""
        check_result = {
            'check': check_name,
            'status': status,
            'severity': severity,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        
        self.security_report['checks'].append(check_result)
        
        if status == 'PASS':
            self.logger.info(f"✅ {check_name}")
        elif status == 'FAIL':
            self.logger.error(f"❌ {check_name}: {details}")
            if severity in ['HIGH', 'CRITICAL']:
                self.security_report['vulnerabilities'].append(check_result)
        else:
            self.logger.warning(f"⚠️ {check_name}: {details}")
    
    def check_secret_key_security(self):
        """Check Flask secret key security"""
        self.log_check("Secret Key Security", "RUNNING")
        
        try:
            # Check if using default or weak secret key
            from config.production import ProductionConfig
            
            weak_keys = [
                'dev-secret-key-not-for-production',
                'mimi-secret-key-2024',
                'secret-key',
                'flask-secret-key'
            ]
            
            secret_key = os.environ.get('SECRET_KEY', ProductionConfig.SECRET_KEY)
            
            if secret_key in weak_keys:
                self.log_check("Secret Key Security", "FAIL", 
                             "Using default or weak secret key", "CRITICAL")
                self.security_report['recommendations'].append(
                    "Generate a strong, random secret key using secrets.token_hex(32)"
                )
                return False
            
            if len(secret_key) < 32:
                self.log_check("Secret Key Security", "FAIL", 
                             "Secret key too short (< 32 characters)", "HIGH")
                return False
            
            self.log_check("Secret Key Security", "PASS", "Strong secret key configured")
            return True
            
        except Exception as e:
            self.log_check("Secret Key Security", "FAIL", str(e), "HIGH")
            return False
    
    def check_database_security(self):
        """Check database security configuration"""
        self.log_check("Database Security", "RUNNING")
        
        try:
            db_path = self.base_path / 'database' / 'budget_elasticity.db'
            
            if db_path.exists():
                # Check file permissions
                stat_info = db_path.stat()
                permissions = oct(stat_info.st_mode)[-3:]
                
                if permissions != '600':
                    self.log_check("Database Permissions", "FAIL", 
                                 f"Database file permissions too permissive: {permissions}", "MEDIUM")
                    self.security_report['recommendations'].append(
                        "Set database file permissions to 600 (owner read/write only)"
                    )
                else:
                    self.log_check("Database Permissions", "PASS", "Secure file permissions")
            
            # Check for SQL injection vulnerabilities in code
            self.check_sql_injection_vulnerabilities()
            
            return True
            
        except Exception as e:
            self.log_check("Database Security", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_sql_injection_vulnerabilities(self):
        """Check for potential SQL injection vulnerabilities"""
        self.log_check("SQL Injection Check", "RUNNING")
        
        vulnerable_patterns = [
            r'execute\s*\(\s*["\'].*%.*["\']',  # String formatting in SQL
            r'execute\s*\(\s*.*\+.*\)',         # String concatenation in SQL
            r'f["\'].*{.*}.*["\']',             # f-string in SQL
        ]
        
        python_files = list(self.base_path.rglob('*.py'))
        vulnerabilities_found = 0
        
        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                for pattern in vulnerable_patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    if matches:
                        vulnerabilities_found += len(matches)
                        self.log_check("SQL Injection Vulnerability", "FAIL", 
                                     f"Potential SQL injection in {file_path}: {matches[0]}", "HIGH")
                        
            except Exception:
                continue
        
        if vulnerabilities_found == 0:
            self.log_check("SQL Injection Check", "PASS", "No SQL injection vulnerabilities found")
        else:
            self.security_report['recommendations'].append(
                "Use parameterized queries instead of string formatting/concatenation in SQL"
            )
    
    def check_input_validation(self):
        """Check input validation implementation"""
        self.log_check("Input Validation", "RUNNING")
        
        try:
            # Check if input validation is implemented
            app_py = self.base_path / 'app.py'
            
            with open(app_py, 'r') as f:
                content = f.read()
            
            validation_indicators = [
                'request.get_json()',
                'validate_',
                'marshmallow',
                'wtforms',
                'sanitize'
            ]
            
            validation_found = any(indicator in content for indicator in validation_indicators)
            
            if validation_found:
                self.log_check("Input Validation", "PASS", "Input validation implemented")
            else:
                self.log_check("Input Validation", "FAIL", 
                             "No input validation found", "MEDIUM")
                self.security_report['recommendations'].append(
                    "Implement comprehensive input validation for all user inputs"
                )
            
            return validation_found
            
        except Exception as e:
            self.log_check("Input Validation", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_xss_protection(self):
        """Check Cross-Site Scripting (XSS) protection"""
        self.log_check("XSS Protection", "RUNNING")
        
        try:
            # Check templates for potential XSS vulnerabilities
            template_files = list((self.base_path / 'templates').rglob('*.html'))
            
            xss_vulnerabilities = 0
            for template_file in template_files:
                with open(template_file, 'r') as f:
                    content = f.read()
                
                # Check for unescaped variables
                unescaped_patterns = [
                    r'\{\{\s*[^|]*\s*\|\s*safe\s*\}\}',  # |safe filter
                    r'\{\{\s*[^}]*\s*\}\}(?![^<]*>)',     # Variables outside HTML tags
                ]
                
                for pattern in unescaped_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        xss_vulnerabilities += len(matches)
                        self.log_check("XSS Vulnerability", "FAIL", 
                                     f"Potential XSS in {template_file}: {matches[0]}", "MEDIUM")
            
            if xss_vulnerabilities == 0:
                self.log_check("XSS Protection", "PASS", "No XSS vulnerabilities found")
            else:
                self.security_report['recommendations'].append(
                    "Ensure all user input is properly escaped in templates"
                )
            
            return xss_vulnerabilities == 0
            
        except Exception as e:
            self.log_check("XSS Protection", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_csrf_protection(self):
        """Check CSRF protection implementation"""
        self.log_check("CSRF Protection", "RUNNING")
        
        try:
            from config.production import ProductionConfig
            
            if hasattr(ProductionConfig, 'WTF_CSRF_ENABLED') and ProductionConfig.WTF_CSRF_ENABLED:
                self.log_check("CSRF Protection", "PASS", "CSRF protection enabled")
                return True
            else:
                self.log_check("CSRF Protection", "FAIL", 
                             "CSRF protection not enabled", "MEDIUM")
                self.security_report['recommendations'].append(
                    "Enable CSRF protection in production configuration"
                )
                return False
                
        except Exception as e:
            self.log_check("CSRF Protection", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_https_configuration(self):
        """Check HTTPS and SSL configuration"""
        self.log_check("HTTPS Configuration", "RUNNING")
        
        try:
            from config.production import ProductionConfig
            
            if hasattr(ProductionConfig, 'SSL_REDIRECT') and ProductionConfig.SSL_REDIRECT:
                self.log_check("HTTPS Redirect", "PASS", "HTTPS redirect enabled")
            else:
                self.log_check("HTTPS Redirect", "FAIL", 
                             "HTTPS redirect not enabled", "MEDIUM")
                self.security_report['recommendations'].append(
                    "Enable HTTPS redirect in production"
                )
            
            # Check security headers
            if hasattr(ProductionConfig, 'SECURITY_HEADERS'):
                self.log_check("Security Headers", "PASS", "Security headers configured")
            else:
                self.log_check("Security Headers", "FAIL", 
                             "Security headers not configured", "MEDIUM")
                self.security_report['recommendations'].append(
                    "Configure security headers (HSTS, CSP, X-Frame-Options, etc.)"
                )
            
            return True
            
        except Exception as e:
            self.log_check("HTTPS Configuration", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_authentication_security(self):
        """Check authentication implementation security"""
        self.log_check("Authentication Security", "RUNNING")
        
        try:
            app_py = self.base_path / 'app.py'
            
            with open(app_py, 'r') as f:
                content = f.read()
            
            # Check for secure session configuration
            session_security_indicators = [
                'session.permanent',
                'PERMANENT_SESSION_LIFETIME',
                'SESSION_COOKIE_SECURE',
                'SESSION_COOKIE_HTTPONLY'
            ]
            
            secure_session = any(indicator in content for indicator in session_security_indicators)
            
            if secure_session:
                self.log_check("Session Security", "PASS", "Secure session configuration found")
            else:
                self.log_check("Session Security", "FAIL", 
                             "Insecure session configuration", "MEDIUM")
                self.security_report['recommendations'].append(
                    "Configure secure session settings (HTTPOnly, Secure, SameSite)"
                )
            
            # Check for password hashing (if applicable)
            password_security = any(term in content for term in ['bcrypt', 'pbkdf2', 'scrypt', 'argon2'])
            
            if password_security:
                self.log_check("Password Security", "PASS", "Secure password hashing found")
            else:
                self.log_check("Password Security", "WARNING", 
                             "No password hashing found (may not be applicable)", "LOW")
            
            return True
            
        except Exception as e:
            self.log_check("Authentication Security", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_file_upload_security(self):
        """Check file upload security"""
        self.log_check("File Upload Security", "RUNNING")
        
        try:
            app_py = self.base_path / 'app.py'
            
            with open(app_py, 'r') as f:
                content = f.read()
            
            # Check for file upload security measures
            security_measures = [
                'secure_filename',
                'ALLOWED_EXTENSIONS',
                'MAX_CONTENT_LENGTH'
            ]
            
            measures_found = sum(1 for measure in security_measures if measure in content)
            
            if measures_found >= 2:
                self.log_check("File Upload Security", "PASS", 
                             f"File upload security measures found: {measures_found}/3")
            else:
                self.log_check("File Upload Security", "FAIL", 
                             "Insufficient file upload security measures", "MEDIUM")
                self.security_report['recommendations'].append(
                    "Implement file upload security: filename sanitization, extension validation, size limits"
                )
            
            return measures_found >= 2
            
        except Exception as e:
            self.log_check("File Upload Security", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_dependency_vulnerabilities(self):
        """Check for known vulnerabilities in dependencies"""
        self.log_check("Dependency Vulnerabilities", "RUNNING")
        
        try:
            # Run safety check if available
            result = subprocess.run([
                sys.executable, '-m', 'pip', 'install', 'safety'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                # Run safety check
                safety_result = subprocess.run([
                    sys.executable, '-m', 'safety', 'check', '--json'
                ], capture_output=True, text=True)
                
                if safety_result.returncode == 0:
                    vulnerabilities = json.loads(safety_result.stdout)
                    
                    if vulnerabilities:
                        self.log_check("Dependency Vulnerabilities", "FAIL", 
                                     f"Found {len(vulnerabilities)} vulnerable dependencies", "HIGH")
                        for vuln in vulnerabilities:
                            self.security_report['vulnerabilities'].append({
                                'type': 'dependency',
                                'package': vuln.get('package'),
                                'vulnerability': vuln.get('vulnerability'),
                                'severity': 'HIGH'
                            })
                        return False
                    else:
                        self.log_check("Dependency Vulnerabilities", "PASS", 
                                     "No known vulnerabilities in dependencies")
                        return True
                else:
                    self.log_check("Dependency Vulnerabilities", "WARNING", 
                                 "Could not run safety check", "LOW")
                    return True
            else:
                self.log_check("Dependency Vulnerabilities", "WARNING", 
                             "Safety package not available", "LOW")
                return True
                
        except Exception as e:
            self.log_check("Dependency Vulnerabilities", "FAIL", str(e), "MEDIUM")
            return False
    
    def check_logging_security(self):
        """Check logging configuration for security"""
        self.log_check("Logging Security", "RUNNING")
        
        try:
            # Check if sensitive data might be logged
            python_files = list(self.base_path.rglob('*.py'))
            
            sensitive_patterns = [
                r'log.*password',
                r'log.*secret',
                r'log.*token',
                r'print.*password',
                r'print.*secret'
            ]
            
            sensitive_logging_found = False
            
            for file_path in python_files:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read().lower()
                        
                    for pattern in sensitive_patterns:
                        if re.search(pattern, content):
                            sensitive_logging_found = True
                            self.log_check("Sensitive Data Logging", "FAIL", 
                                         f"Potential sensitive data logging in {file_path}", "MEDIUM")
                            break
                            
                except Exception:
                    continue
            
            if not sensitive_logging_found:
                self.log_check("Logging Security", "PASS", "No sensitive data logging found")
            else:
                self.security_report['recommendations'].append(
                    "Avoid logging sensitive data (passwords, tokens, secrets)"
                )
            
            return not sensitive_logging_found
            
        except Exception as e:
            self.log_check("Logging Security", "FAIL", str(e), "LOW")
            return False
    
    def calculate_security_score(self):
        """Calculate overall security score"""
        total_checks = len(self.security_report['checks'])
        passed_checks = sum(1 for check in self.security_report['checks'] if check['status'] == 'PASS')
        critical_failures = sum(1 for vuln in self.security_report['vulnerabilities'] if vuln.get('severity') == 'CRITICAL')
        high_failures = sum(1 for vuln in self.security_report['vulnerabilities'] if vuln.get('severity') == 'HIGH')
        
        if total_checks == 0:
            return 0
        
        base_score = (passed_checks / total_checks) * 100
        
        # Deduct points for critical and high severity issues
        penalty = (critical_failures * 20) + (high_failures * 10)
        
        final_score = max(0, base_score - penalty)
        
        return round(final_score, 1)
    
    def generate_security_report(self):
        """Generate comprehensive security report"""
        self.security_report['score'] = self.calculate_security_score()
        
        # Add summary
        self.security_report['summary'] = {
            'total_checks': len(self.security_report['checks']),
            'passed_checks': sum(1 for check in self.security_report['checks'] if check['status'] == 'PASS'),
            'failed_checks': sum(1 for check in self.security_report['checks'] if check['status'] == 'FAIL'),
            'critical_vulnerabilities': sum(1 for vuln in self.security_report['vulnerabilities'] if vuln.get('severity') == 'CRITICAL'),
            'high_vulnerabilities': sum(1 for vuln in self.security_report['vulnerabilities'] if vuln.get('severity') == 'HIGH'),
            'medium_vulnerabilities': sum(1 for vuln in self.security_report['vulnerabilities'] if vuln.get('severity') == 'MEDIUM'),
            'recommendations_count': len(self.security_report['recommendations'])
        }
        
        # Save report
        with open('security_audit_report.json', 'w') as f:
            json.dump(self.security_report, f, indent=2)
        
        return self.security_report
    
    def run_security_audit(self):
        """Run comprehensive security audit"""
        self.logger.info("🔒 Starting MIMI Budget Elasticity security audit")
        
        security_checks = [
            self.check_secret_key_security,
            self.check_database_security,
            self.check_input_validation,
            self.check_xss_protection,
            self.check_csrf_protection,
            self.check_https_configuration,
            self.check_authentication_security,
            self.check_file_upload_security,
            self.check_dependency_vulnerabilities,
            self.check_logging_security
        ]
        
        for check in security_checks:
            try:
                check()
            except Exception as e:
                self.logger.error(f"Error running {check.__name__}: {e}")
        
        # Generate final report
        report = self.generate_security_report()
        
        # Log summary
        self.logger.info(f"🔒 Security audit completed")
        self.logger.info(f"📊 Security Score: {report['score']}/100")
        self.logger.info(f"✅ Passed: {report['summary']['passed_checks']}")
        self.logger.info(f"❌ Failed: {report['summary']['failed_checks']}")
        self.logger.info(f"🚨 Critical: {report['summary']['critical_vulnerabilities']}")
        self.logger.info(f"⚠️ High: {report['summary']['high_vulnerabilities']}")
        self.logger.info(f"💡 Recommendations: {report['summary']['recommendations_count']}")
        
        if report['score'] >= 80:
            self.logger.info("🎉 Security posture is GOOD")
        elif report['score'] >= 60:
            self.logger.warning("⚠️ Security posture needs IMPROVEMENT")
        else:
            self.logger.error("🚨 Security posture is POOR - immediate action required")
        
        return report

if __name__ == '__main__':
    security = SecurityHardening()
    report = security.run_security_audit()
    
    # Exit with error code if security score is too low
    sys.exit(0 if report['score'] >= 70 else 1)
