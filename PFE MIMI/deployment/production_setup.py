# 🚀 Production Setup and Deployment Script for MIMI Budget Elasticity

import os
import sys
import subprocess
import logging
import shutil
import sqlite3
import json
from pathlib import Path
from datetime import datetime
import psutil
import requests

class ProductionSetup:
    """Production deployment and setup manager"""
    
    def __init__(self, config_env='production'):
        self.config_env = config_env
        self.setup_logging()
        self.base_path = Path(__file__).parent.parent
        self.deployment_log = []
        
    def setup_logging(self):
        """Configure logging for deployment"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('deployment.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_step(self, step, status, details=None):
        """Log deployment step"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'step': step,
            'status': status,
            'details': details
        }
        self.deployment_log.append(entry)
        
        if status == 'SUCCESS':
            self.logger.info(f"✅ {step}")
        elif status == 'ERROR':
            self.logger.error(f"❌ {step}: {details}")
        else:
            self.logger.info(f"🔄 {step}")
    
    def check_system_requirements(self):
        """Check system requirements for production deployment"""
        self.log_step("Checking system requirements", "RUNNING")
        
        requirements = {
            'python_version': (3, 9),
            'memory_gb': 4,
            'disk_space_gb': 10,
            'cpu_cores': 2
        }
        
        # Check Python version
        python_version = sys.version_info[:2]
        if python_version < requirements['python_version']:
            self.log_step("Python version check", "ERROR", 
                         f"Python {requirements['python_version']} required, found {python_version}")
            return False
        
        # Check memory
        memory_gb = psutil.virtual_memory().total / (1024**3)
        if memory_gb < requirements['memory_gb']:
            self.log_step("Memory check", "ERROR", 
                         f"{requirements['memory_gb']}GB RAM required, found {memory_gb:.1f}GB")
            return False
        
        # Check disk space
        import platform
        disk_path = 'C:' if platform.system() == 'Windows' else '/'

        try:
            disk_usage = psutil.disk_usage(disk_path)
            disk_free_gb = disk_usage.free / (1024**3)
        except Exception:
            disk_free_gb = 0.0
        if disk_free_gb < requirements['disk_space_gb']:
            self.log_step("Disk space check", "ERROR", 
                         f"{requirements['disk_space_gb']}GB free space required, found {disk_free_gb:.1f}GB")
            return False
        
        # Check CPU cores
        cpu_cores = psutil.cpu_count()
        if cpu_cores < requirements['cpu_cores']:
            self.log_step("CPU cores check", "ERROR", 
                         f"{requirements['cpu_cores']} CPU cores required, found {cpu_cores}")
            return False
        
        self.log_step("System requirements check", "SUCCESS", 
                     f"Python {python_version}, {memory_gb:.1f}GB RAM, {disk_free_gb:.1f}GB free, {cpu_cores} cores")
        return True
    
    def create_directory_structure(self):
        """Create production directory structure"""
        self.log_step("Creating directory structure", "RUNNING")
        
        directories = [
            '/var/log/mimi',
            '/var/uploads/mimi',
            '/var/backups/mimi',
            '/opt/mimi/models',
            '/opt/mimi/config',
            '/etc/mimi'
        ]
        
        try:
            for directory in directories:
                os.makedirs(directory, exist_ok=True)
                # Set appropriate permissions
                os.chmod(directory, 0o755)
            
            self.log_step("Directory structure creation", "SUCCESS")
            return True
        except Exception as e:
            self.log_step("Directory structure creation", "ERROR", str(e))
            return False
    
    def install_dependencies(self):
        """Install Python dependencies"""
        self.log_step("Installing dependencies", "RUNNING")
        
        try:
            # Install production requirements
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', '-r', 
                str(self.base_path / 'requirements.txt')
            ], check=True, capture_output=True, text=True)
            
            # Install additional production packages
            production_packages = [
                'gunicorn>=20.1.0',
                'redis>=4.5.0',
                'psycopg2-binary>=2.9.0',  # For PostgreSQL support
                'prometheus-client>=0.16.0',
                'flask-limiter>=3.0.0'
            ]
            
            for package in production_packages:
                subprocess.run([
                    sys.executable, '-m', 'pip', 'install', package
                ], check=True, capture_output=True, text=True)
            
            self.log_step("Dependencies installation", "SUCCESS")
            return True
        except subprocess.CalledProcessError as e:
            self.log_step("Dependencies installation", "ERROR", e.stderr)
            return False
    
    def setup_database(self):
        """Set up production database"""
        self.log_step("Setting up database", "RUNNING")
        
        try:
            # Import database setup
            sys.path.append(str(self.base_path))
            from database.migrations import run_migrations
            from database.budget_elasticity_db import BudgetElasticityDB
            
            # Run database migrations
            db_service = BudgetElasticityDB()
            db_service.initialize_database()
            
            # Run any pending migrations
            run_migrations()
            
            # Verify database setup
            if self.verify_database():
                self.log_step("Database setup", "SUCCESS")
                return True
            else:
                self.log_step("Database setup", "ERROR", "Database verification failed")
                return False
                
        except Exception as e:
            self.log_step("Database setup", "ERROR", str(e))
            return False
    
    def verify_database(self):
        """Verify database is properly set up"""
        try:
            from database.budget_elasticity_db import BudgetElasticityDB
            db_service = BudgetElasticityDB()
            
            # Test basic operations
            test_scenario = {
                'name': 'deployment_test',
                'description': 'Test scenario for deployment verification',
                'parameters': json.dumps({
                    'city': 'Casablanca',
                    'sector': 'Technology',
                    'bank': 'BMCE',
                    'campaign_type': 'Email',
                    'budget_allocated': 10000,
                    'client_count': 1000
                }),
                'created_by': 'system'
            }
            
            # Save and retrieve test scenario
            scenario_id = db_service.save_scenario(test_scenario)
            retrieved = db_service.get_scenario(scenario_id)
            
            if retrieved and retrieved['name'] == 'deployment_test':
                # Clean up test data
                db_service.delete_scenario(scenario_id)
                return True
            
            return False
        except Exception:
            return False
    
    def setup_models(self):
        """Set up ML models for production"""
        self.log_step("Setting up ML models", "RUNNING")
        
        try:
            models_source = self.base_path / 'models'
            models_dest = Path('/opt/mimi/models')
            
            # Copy model files
            model_files = [
                'response_model.joblib',
                'revenue_model.joblib',
                'roi_model.joblib',
                'city_encoder.joblib',
                'sector_encoder.joblib',
                'bank_encoder.joblib',
                'campaign_type_encoder.joblib',
                'city_size_encoder.joblib',
                'response_scaler.joblib'
            ]
            
            for model_file in model_files:
                source_path = models_source / model_file
                dest_path = models_dest / model_file
                
                if source_path.exists():
                    shutil.copy2(source_path, dest_path)
                    os.chmod(dest_path, 0o644)
                else:
                    self.log_step("Model setup", "ERROR", f"Missing model file: {model_file}")
                    return False
            
            # Verify models can be loaded
            if self.verify_models():
                self.log_step("ML models setup", "SUCCESS")
                return True
            else:
                self.log_step("ML models setup", "ERROR", "Model verification failed")
                return False
                
        except Exception as e:
            self.log_step("ML models setup", "ERROR", str(e))
            return False
    
    def verify_models(self):
        """Verify ML models can be loaded"""
        try:
            import joblib
            models_path = Path('/opt/mimi/models')
            
            # Test loading each model
            model_files = ['response_model.joblib', 'revenue_model.joblib', 'roi_model.joblib']
            for model_file in model_files:
                model_path = models_path / model_file
                model = joblib.load(model_path)
                if not hasattr(model, 'predict'):
                    return False
            
            return True
        except Exception:
            return False
    
    def setup_configuration(self):
        """Set up production configuration"""
        self.log_step("Setting up configuration", "RUNNING")
        
        try:
            # Copy configuration files
            config_source = self.base_path / 'config'
            config_dest = Path('/etc/mimi')
            
            shutil.copy2(config_source / 'production.py', config_dest / 'production.py')
            
            # Create environment file template
            env_template = """# MIMI Budget Elasticity Production Environment Variables

# Security
SECRET_KEY=your-secret-key-here
FLASK_ENV=production

# Database
DATABASE_URL=sqlite:///var/lib/mimi/budget_elasticity.db
DATABASE_POOL_SIZE=20

# Redis
REDIS_URL=redis://localhost:6379/0

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/mimi/budget_elasticity.log

# Email (for alerts)
MAIL_SERVER=smtp.example.com
MAIL_PORT=587
MAIL_USERNAME=alerts@example.com
MAIL_PASSWORD=your-email-password
ALERT_EMAIL_RECIPIENTS=admin@example.com,ops@example.com

# Performance
METRICS_RETENTION_DAYS=30
BACKUP_RETENTION_DAYS=30
"""
            
            with open('/etc/mimi/environment.env', 'w') as f:
                f.write(env_template)
            
            self.log_step("Configuration setup", "SUCCESS")
            return True
        except Exception as e:
            self.log_step("Configuration setup", "ERROR", str(e))
            return False
    
    def setup_systemd_service(self):
        """Set up systemd service for production"""
        self.log_step("Setting up systemd service", "RUNNING")
        
        service_content = f"""[Unit]
Description=MIMI Budget Elasticity Web Application
After=network.target

[Service]
Type=exec
User=mimi
Group=mimi
WorkingDirectory={self.base_path}
Environment=PATH={self.base_path}/venv/bin
EnvironmentFile=/etc/mimi/environment.env
ExecStart={self.base_path}/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 120 app:app
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
        
        try:
            with open('/etc/systemd/system/mimi-budget-elasticity.service', 'w') as f:
                f.write(service_content)
            
            # Reload systemd and enable service
            subprocess.run(['systemctl', 'daemon-reload'], check=True)
            subprocess.run(['systemctl', 'enable', 'mimi-budget-elasticity'], check=True)
            
            self.log_step("Systemd service setup", "SUCCESS")
            return True
        except Exception as e:
            self.log_step("Systemd service setup", "ERROR", str(e))
            return False
    
    def setup_nginx(self):
        """Set up Nginx reverse proxy"""
        self.log_step("Setting up Nginx", "RUNNING")
        
        nginx_config = """server {
    listen 80;
    server_name your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL Configuration
    ssl_certificate /etc/ssl/certs/mimi.crt;
    ssl_certificate_key /etc/ssl/private/mimi.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    
    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options DENY always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Gzip Compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;
    
    # Static Files
    location /static/ {
        alias /opt/mimi/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Main Application
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }
    
    # Health Check
    location /health {
        proxy_pass http://127.0.0.1:5000/health;
        access_log off;
    }
}
"""
        
        try:
            with open('/etc/nginx/sites-available/mimi-budget-elasticity', 'w') as f:
                f.write(nginx_config)
            
            # Enable site
            os.symlink(
                '/etc/nginx/sites-available/mimi-budget-elasticity',
                '/etc/nginx/sites-enabled/mimi-budget-elasticity'
            )
            
            self.log_step("Nginx setup", "SUCCESS")
            return True
        except Exception as e:
            self.log_step("Nginx setup", "ERROR", str(e))
            return False
    
    def run_health_check(self):
        """Run comprehensive health check"""
        self.log_step("Running health check", "RUNNING")
        
        try:
            # Start the service temporarily for testing
            subprocess.run(['systemctl', 'start', 'mimi-budget-elasticity'], check=True)
            
            # Wait for service to start
            import time
            time.sleep(10)
            
            # Test health endpoint
            response = requests.get('http://localhost:5000/health', timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                if health_data.get('status') == 'healthy':
                    self.log_step("Health check", "SUCCESS", "All systems operational")
                    return True
            
            self.log_step("Health check", "ERROR", "Health endpoint failed")
            return False
            
        except Exception as e:
            self.log_step("Health check", "ERROR", str(e))
            return False
        finally:
            # Stop the service
            subprocess.run(['systemctl', 'stop', 'mimi-budget-elasticity'], check=False)
    
    def generate_deployment_report(self):
        """Generate deployment report"""
        report = {
            'deployment_timestamp': datetime.now().isoformat(),
            'environment': self.config_env,
            'steps': self.deployment_log,
            'success': all(step['status'] == 'SUCCESS' for step in self.deployment_log if step['status'] in ['SUCCESS', 'ERROR']),
            'system_info': {
                'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
                'platform': sys.platform,
                'cpu_count': psutil.cpu_count(),
                'memory_gb': round(psutil.virtual_memory().total / (1024**3), 2),
                'disk_free_gb': round(psutil.disk_usage('/').free / (1024**3), 2)
            }
        }
        
        # Save report
        with open('deployment_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def deploy(self):
        """Run complete production deployment"""
        self.logger.info("🚀 Starting MIMI Budget Elasticity production deployment")
        
        steps = [
            self.check_system_requirements,
            self.create_directory_structure,
            self.install_dependencies,
            self.setup_database,
            self.setup_models,
            self.setup_configuration,
            self.setup_systemd_service,
            self.setup_nginx,
            self.run_health_check
        ]
        
        for step in steps:
            if not step():
                self.logger.error(f"❌ Deployment failed at step: {step.__name__}")
                break
        else:
            self.logger.info("✅ Deployment completed successfully!")
        
        # Generate report
        report = self.generate_deployment_report()
        
        if report['success']:
            self.logger.info("🎉 MIMI Budget Elasticity is ready for production!")
        else:
            self.logger.error("💥 Deployment completed with errors. Check deployment_report.json for details.")
        
        return report

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='MIMI Budget Elasticity Production Setup')
    parser.add_argument('--env', default='production', choices=['production', 'staging'],
                       help='Deployment environment')
    parser.add_argument('--skip-health-check', action='store_true',
                       help='Skip health check step')
    
    args = parser.parse_args()
    
    setup = ProductionSetup(args.env)
    report = setup.deploy()
    
    sys.exit(0 if report['success'] else 1)
