# 📊 Production Monitoring and Alerting System for MIMI Budget Elasticity

import os
import sys
import time
import json
import logging
import psutil
import sqlite3
import smtplib
import requests
from datetime import datetime, timedelta
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from pathlib import Path
import threading
from collections import defaultdict, deque
import subprocess

class ProductionMonitor:
    """Production monitoring and alerting system"""
    
    def __init__(self, config_path=None):
        self.setup_logging()
        self.base_path = Path(__file__).parent.parent
        self.config = self.load_config(config_path)
        self.metrics_db = self.setup_metrics_database()
        self.alert_history = deque(maxlen=1000)
        self.running = False
        
        # Metrics storage
        self.metrics = {
            'system': deque(maxlen=1440),  # 24 hours of minute data
            'application': deque(maxlen=1440),
            'database': deque(maxlen=1440),
            'api': deque(maxlen=1440)
        }
        
    def setup_logging(self):
        """Configure monitoring logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - MONITOR - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('monitoring.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def load_config(self, config_path):
        """Load monitoring configuration"""
        default_config = {
            'monitoring_interval': 60,  # seconds
            'alert_thresholds': {
                'cpu_usage': 80.0,
                'memory_usage': 85.0,
                'disk_usage': 90.0,
                'response_time': 2000.0,  # milliseconds
                'error_rate': 5.0,  # percentage
                'database_connections': 18  # out of 20 max
            },
            'email_alerts': {
                'enabled': True,
                'smtp_server': os.environ.get('MAIL_SERVER', 'localhost'),
                'smtp_port': int(os.environ.get('MAIL_PORT', '587')),
                'username': os.environ.get('MAIL_USERNAME'),
                'password': os.environ.get('MAIL_PASSWORD'),
                'recipients': os.environ.get('ALERT_EMAIL_RECIPIENTS', '').split(',')
            },
            'health_check_url': 'http://localhost:5000/api/health',
            'metrics_retention_days': 30
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def setup_metrics_database(self):
        """Set up metrics database"""
        db_path = self.base_path / 'monitoring' / 'metrics.db'
        db_path.parent.mkdir(exist_ok=True)
        
        conn = sqlite3.connect(str(db_path))
        
        # Create metrics tables
        conn.execute('''
            CREATE TABLE IF NOT EXISTS system_metrics (
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                cpu_usage REAL,
                memory_usage REAL,
                disk_usage REAL,
                network_io_sent INTEGER,
                network_io_recv INTEGER
            )
        ''')
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS application_metrics (
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                response_time REAL,
                request_count INTEGER,
                error_count INTEGER,
                active_sessions INTEGER,
                cache_hit_rate REAL
            )
        ''')
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS database_metrics (
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                connection_count INTEGER,
                query_time REAL,
                database_size INTEGER,
                table_count INTEGER
            )
        ''')
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT,
                severity TEXT,
                message TEXT,
                resolved BOOLEAN DEFAULT FALSE
            )
        ''')
        
        # Create indexes
        conn.execute('CREATE INDEX IF NOT EXISTS idx_system_timestamp ON system_metrics(timestamp)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_app_timestamp ON application_metrics(timestamp)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_db_timestamp ON database_metrics(timestamp)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp)')
        
        conn.commit()
        return conn
    
    def collect_system_metrics(self):
        """Collect system-level metrics"""
        try:
            # CPU usage
            cpu_usage = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_usage = memory.percent
            
            # Disk usage
            import platform
            disk_path = 'C:' if platform.system() == 'Windows' else '/'

            try:
                disk = psutil.disk_usage(disk_path)
                disk_usage = (disk.used / disk.total) * 100
            except Exception:
                disk_usage = 0.0
            
            # Network I/O
            network = psutil.net_io_counters()
            
            metrics = {
                'timestamp': datetime.now(),
                'cpu_usage': cpu_usage,
                'memory_usage': memory_usage,
                'disk_usage': disk_usage,
                'network_io_sent': network.bytes_sent,
                'network_io_recv': network.bytes_recv
            }
            
            # Store in memory
            self.metrics['system'].append(metrics)
            
            # Store in database
            self.metrics_db.execute('''
                INSERT INTO system_metrics (cpu_usage, memory_usage, disk_usage, network_io_sent, network_io_recv)
                VALUES (?, ?, ?, ?, ?)
            ''', (cpu_usage, memory_usage, disk_usage, network.bytes_sent, network.bytes_recv))
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error collecting system metrics: {e}")
            return None
    
    def collect_application_metrics(self):
        """Collect application-level metrics"""
        try:
            # Health check
            start_time = time.time()
            response = requests.get(self.config['health_check_url'], timeout=10)
            response_time = (time.time() - start_time) * 1000  # milliseconds
            
            # Parse health check response
            if response.status_code == 200:
                health_data = response.json()
                
                metrics = {
                    'timestamp': datetime.now(),
                    'response_time': response_time,
                    'request_count': health_data.get('metrics', {}).get('request_count', 0),
                    'error_count': health_data.get('metrics', {}).get('error_count', 0),
                    'active_sessions': health_data.get('metrics', {}).get('active_sessions', 0),
                    'cache_hit_rate': health_data.get('metrics', {}).get('cache_hit_rate', 0.0)
                }
            else:
                metrics = {
                    'timestamp': datetime.now(),
                    'response_time': response_time,
                    'request_count': 0,
                    'error_count': 1,  # Health check failed
                    'active_sessions': 0,
                    'cache_hit_rate': 0.0
                }
            
            # Store in memory
            self.metrics['application'].append(metrics)
            
            # Store in database
            self.metrics_db.execute('''
                INSERT INTO application_metrics (response_time, request_count, error_count, active_sessions, cache_hit_rate)
                VALUES (?, ?, ?, ?, ?)
            ''', (metrics['response_time'], metrics['request_count'], metrics['error_count'], 
                  metrics['active_sessions'], metrics['cache_hit_rate']))
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error collecting application metrics: {e}")
            return {
                'timestamp': datetime.now(),
                'response_time': 0,
                'request_count': 0,
                'error_count': 1,
                'active_sessions': 0,
                'cache_hit_rate': 0.0
            }
    
    def collect_database_metrics(self):
        """Collect database metrics"""
        try:
            db_path = self.base_path / 'database' / 'budget_elasticity.db'
            
            if not db_path.exists():
                return None
            
            # Database size
            db_size = db_path.stat().st_size
            
            # Connect to database
            conn = sqlite3.connect(str(db_path))
            
            # Count tables
            cursor = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
            table_count = cursor.fetchone()[0]
            
            # Simulate connection count (SQLite doesn't have this)
            connection_count = 1
            
            # Measure query time
            start_time = time.time()
            conn.execute("SELECT COUNT(*) FROM budget_scenarios")
            query_time = (time.time() - start_time) * 1000
            
            conn.close()
            
            metrics = {
                'timestamp': datetime.now(),
                'connection_count': connection_count,
                'query_time': query_time,
                'database_size': db_size,
                'table_count': table_count
            }
            
            # Store in memory
            self.metrics['database'].append(metrics)
            
            # Store in database
            self.metrics_db.execute('''
                INSERT INTO database_metrics (connection_count, query_time, database_size, table_count)
                VALUES (?, ?, ?, ?)
            ''', (connection_count, query_time, db_size, table_count))
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error collecting database metrics: {e}")
            return None
    
    def check_thresholds(self, metrics):
        """Check metrics against alert thresholds"""
        alerts = []
        thresholds = self.config['alert_thresholds']
        
        # System alerts
        if 'system' in metrics and metrics['system']:
            sys_metrics = metrics['system']
            
            if sys_metrics['cpu_usage'] > thresholds['cpu_usage']:
                alerts.append({
                    'type': 'system',
                    'severity': 'HIGH',
                    'message': f"High CPU usage: {sys_metrics['cpu_usage']:.1f}%"
                })
            
            if sys_metrics['memory_usage'] > thresholds['memory_usage']:
                alerts.append({
                    'type': 'system',
                    'severity': 'HIGH',
                    'message': f"High memory usage: {sys_metrics['memory_usage']:.1f}%"
                })
            
            if sys_metrics['disk_usage'] > thresholds['disk_usage']:
                alerts.append({
                    'type': 'system',
                    'severity': 'CRITICAL',
                    'message': f"High disk usage: {sys_metrics['disk_usage']:.1f}%"
                })
        
        # Application alerts
        if 'application' in metrics and metrics['application']:
            app_metrics = metrics['application']
            
            if app_metrics['response_time'] > thresholds['response_time']:
                alerts.append({
                    'type': 'application',
                    'severity': 'MEDIUM',
                    'message': f"Slow response time: {app_metrics['response_time']:.0f}ms"
                })
            
            # Calculate error rate
            if app_metrics['request_count'] > 0:
                error_rate = (app_metrics['error_count'] / app_metrics['request_count']) * 100
                if error_rate > thresholds['error_rate']:
                    alerts.append({
                        'type': 'application',
                        'severity': 'HIGH',
                        'message': f"High error rate: {error_rate:.1f}%"
                    })
        
        # Database alerts
        if 'database' in metrics and metrics['database']:
            db_metrics = metrics['database']
            
            if db_metrics['connection_count'] > thresholds['database_connections']:
                alerts.append({
                    'type': 'database',
                    'severity': 'MEDIUM',
                    'message': f"High database connections: {db_metrics['connection_count']}"
                })
        
        return alerts
    
    def send_alert_email(self, alert):
        """Send alert via email"""
        if not self.config['email_alerts']['enabled']:
            return False
        
        try:
            email_config = self.config['email_alerts']
            
            # Create message
            msg = MimeMultipart()
            msg['From'] = email_config['username']
            msg['To'] = ', '.join(email_config['recipients'])
            msg['Subject'] = f"MIMI Alert: {alert['severity']} - {alert['type']}"
            
            # Email body
            body = f"""
MIMI Budget Elasticity Alert

Severity: {alert['severity']}
Type: {alert['type']}
Time: {alert['timestamp']}
Message: {alert['message']}

System Status:
- CPU Usage: {self.get_latest_metric('system', 'cpu_usage'):.1f}%
- Memory Usage: {self.get_latest_metric('system', 'memory_usage'):.1f}%
- Disk Usage: {self.get_latest_metric('system', 'disk_usage'):.1f}%
- Response Time: {self.get_latest_metric('application', 'response_time'):.0f}ms

Please investigate immediately.

MIMI Monitoring System
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
            server.quit()
            
            self.logger.info(f"Alert email sent: {alert['message']}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send alert email: {e}")
            return False
    
    def process_alerts(self, alerts):
        """Process and send alerts"""
        for alert in alerts:
            alert['timestamp'] = datetime.now().isoformat()
            
            # Store alert in database
            self.metrics_db.execute('''
                INSERT INTO alerts (alert_type, severity, message)
                VALUES (?, ?, ?)
            ''', (alert['type'], alert['severity'], alert['message']))
            
            # Add to history
            self.alert_history.append(alert)
            
            # Send email alert
            if alert['severity'] in ['HIGH', 'CRITICAL']:
                self.send_alert_email(alert)
            
            # Log alert
            if alert['severity'] == 'CRITICAL':
                self.logger.critical(f"🚨 {alert['message']}")
            elif alert['severity'] == 'HIGH':
                self.logger.error(f"❌ {alert['message']}")
            else:
                self.logger.warning(f"⚠️ {alert['message']}")
    
    def get_latest_metric(self, category, metric_name):
        """Get latest metric value"""
        try:
            if category in self.metrics and self.metrics[category]:
                return self.metrics[category][-1].get(metric_name, 0)
            return 0
        except Exception:
            return 0
    
    def cleanup_old_metrics(self):
        """Clean up old metrics from database"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.config['metrics_retention_days'])
            
            tables = ['system_metrics', 'application_metrics', 'database_metrics', 'alerts']
            
            for table in tables:
                self.metrics_db.execute(f'''
                    DELETE FROM {table} WHERE timestamp < ?
                ''', (cutoff_date,))
            
            self.metrics_db.commit()
            self.logger.info("Old metrics cleaned up")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up metrics: {e}")
    
    def generate_status_report(self):
        """Generate current status report"""
        try:
            latest_metrics = {
                'system': self.metrics['system'][-1] if self.metrics['system'] else {},
                'application': self.metrics['application'][-1] if self.metrics['application'] else {},
                'database': self.metrics['database'][-1] if self.metrics['database'] else {}
            }
            
            # Recent alerts
            recent_alerts = [alert for alert in self.alert_history 
                           if datetime.fromisoformat(alert['timestamp']) > datetime.now() - timedelta(hours=1)]
            
            report = {
                'timestamp': datetime.now().isoformat(),
                'status': 'healthy' if not recent_alerts else 'warning',
                'metrics': latest_metrics,
                'recent_alerts': recent_alerts,
                'uptime': self.get_uptime(),
                'thresholds': self.config['alert_thresholds']
            }
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating status report: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def get_uptime(self):
        """Get system uptime"""
        try:
            uptime_seconds = time.time() - psutil.boot_time()
            uptime_hours = uptime_seconds / 3600
            return f"{uptime_hours:.1f} hours"
        except Exception:
            return "unknown"
    
    def monitoring_loop(self):
        """Main monitoring loop"""
        self.logger.info("🔍 Starting production monitoring")
        
        while self.running:
            try:
                # Collect metrics
                system_metrics = self.collect_system_metrics()
                app_metrics = self.collect_application_metrics()
                db_metrics = self.collect_database_metrics()
                
                # Commit database changes
                self.metrics_db.commit()
                
                # Check thresholds and generate alerts
                all_metrics = {
                    'system': system_metrics,
                    'application': app_metrics,
                    'database': db_metrics
                }
                
                alerts = self.check_thresholds(all_metrics)
                if alerts:
                    self.process_alerts(alerts)
                
                # Log status
                if system_metrics:
                    self.logger.info(f"📊 CPU: {system_metrics['cpu_usage']:.1f}% | "
                                   f"Memory: {system_metrics['memory_usage']:.1f}% | "
                                   f"Disk: {system_metrics['disk_usage']:.1f}%")
                
                if app_metrics:
                    self.logger.info(f"🌐 Response: {app_metrics['response_time']:.0f}ms | "
                                   f"Errors: {app_metrics['error_count']}")
                
                # Cleanup old metrics (once per hour)
                if datetime.now().minute == 0:
                    self.cleanup_old_metrics()
                
                # Wait for next interval
                time.sleep(self.config['monitoring_interval'])
                
            except KeyboardInterrupt:
                self.logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(self.config['monitoring_interval'])
    
    def start_monitoring(self):
        """Start monitoring in background thread"""
        if self.running:
            self.logger.warning("Monitoring already running")
            return
        
        self.running = True
        self.monitoring_thread = threading.Thread(target=self.monitoring_loop)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
        
        self.logger.info("🚀 Production monitoring started")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.running = False
        if hasattr(self, 'monitoring_thread'):
            self.monitoring_thread.join(timeout=5)
        
        self.metrics_db.close()
        self.logger.info("🛑 Production monitoring stopped")

def create_monitoring_dashboard():
    """Create simple monitoring dashboard"""
    dashboard_html = """
<!DOCTYPE html>
<html>
<head>
    <title>MIMI Monitoring Dashboard</title>
    <meta http-equiv="refresh" content="30">
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .metric-card { border: 1px solid #ddd; padding: 15px; margin: 10px; border-radius: 5px; }
        .healthy { background-color: #d4edda; }
        .warning { background-color: #fff3cd; }
        .critical { background-color: #f8d7da; }
        .metric-value { font-size: 24px; font-weight: bold; }
    </style>
</head>
<body>
    <h1>MIMI Budget Elasticity Monitoring</h1>
    <div id="dashboard">
        <p>Loading metrics...</p>
    </div>
    
    <script>
        async function loadMetrics() {
            try {
                const response = await fetch('/api/monitoring/status');
                const data = await response.json();
                updateDashboard(data);
            } catch (error) {
                document.getElementById('dashboard').innerHTML = '<p>Error loading metrics</p>';
            }
        }
        
        function updateDashboard(data) {
            const dashboard = document.getElementById('dashboard');
            const metrics = data.metrics;
            
            dashboard.innerHTML = `
                <div class="metric-card ${getStatusClass(metrics.system.cpu_usage, 80)}">
                    <h3>CPU Usage</h3>
                    <div class="metric-value">${metrics.system.cpu_usage?.toFixed(1) || 0}%</div>
                </div>
                <div class="metric-card ${getStatusClass(metrics.system.memory_usage, 85)}">
                    <h3>Memory Usage</h3>
                    <div class="metric-value">${metrics.system.memory_usage?.toFixed(1) || 0}%</div>
                </div>
                <div class="metric-card ${getStatusClass(metrics.application.response_time, 2000)}">
                    <h3>Response Time</h3>
                    <div class="metric-value">${metrics.application.response_time?.toFixed(0) || 0}ms</div>
                </div>
                <div class="metric-card">
                    <h3>Recent Alerts</h3>
                    <div>${data.recent_alerts?.length || 0} alerts in last hour</div>
                </div>
            `;
        }
        
        function getStatusClass(value, threshold) {
            if (!value) return 'healthy';
            return value > threshold ? 'critical' : 'healthy';
        }
        
        // Load metrics on page load and every 30 seconds
        loadMetrics();
        setInterval(loadMetrics, 30000);
    </script>
</body>
</html>
    """
    
    with open('monitoring_dashboard.html', 'w') as f:
        f.write(dashboard_html)

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='MIMI Production Monitoring')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--dashboard', action='store_true', help='Create monitoring dashboard')
    
    args = parser.parse_args()
    
    if args.dashboard:
        create_monitoring_dashboard()
        print("Monitoring dashboard created: monitoring_dashboard.html")
        sys.exit(0)
    
    monitor = ProductionMonitor(args.config)
    
    try:
        monitor.start_monitoring()
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        monitor.stop_monitoring()
        sys.exit(0)
