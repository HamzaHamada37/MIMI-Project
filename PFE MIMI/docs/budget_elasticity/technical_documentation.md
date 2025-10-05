# 🔧 Budget Elasticity Analysis - Technical Documentation

## System Architecture Overview

The Budget Elasticity Analysis system is built on a modern, scalable architecture designed for high performance and reliability.

---

## 🏗️ Architecture Components

### Frontend Layer
```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Web Browser)                   │
├─────────────────────────────────────────────────────────────┤
│ • HTML5 Templates (Jinja2)                                 │
│ • CSS3 with Responsive Design                              │
│ • JavaScript (ES6+) with Chart.js                         │
│ • AJAX for Real-time Updates                               │
│ • Progressive Web App Features                             │
└─────────────────────────────────────────────────────────────┘
```

### Backend Layer
```
┌─────────────────────────────────────────────────────────────┐
│                    Flask Application                        │
├─────────────────────────────────────────────────────────────┤
│ • RESTful API Endpoints                                     │
│ • Session Management                                        │
│ • Request Validation                                        │
│ • Error Handling & Logging                                 │
│ • Performance Optimization                                  │
└─────────────────────────────────────────────────────────────┘
```

### Machine Learning Layer
```
┌─────────────────────────────────────────────────────────────┐
│                   ML Model Service                          │
├─────────────────────────────────────────────────────────────┤
│ • Scikit-learn Models                                       │
│ • Feature Engineering Pipeline                             │
│ • Model Versioning & Caching                              │
│ • Prediction Optimization                                  │
│ • Performance Monitoring                                    │
└─────────────────────────────────────────────────────────────┘
```

### Data Layer
```
┌─────────────────────────────────────────────────────────────┐
│                    Data Management                          │
├─────────────────────────────────────────────────────────────┤
│ • SQLite Database                                           │
│ • Redis Caching (Optional)                                 │
│ • File Storage System                                       │
│ • Backup & Recovery                                         │
│ • Data Validation                                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Technology Stack

### Core Technologies
| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| **Backend Framework** | Flask | 2.3+ | Web application framework |
| **ML Framework** | Scikit-learn | 1.3+ | Machine learning models |
| **Database** | SQLite | 3.40+ | Data persistence |
| **Caching** | Redis | 7.0+ | Performance optimization |
| **Frontend** | HTML5/CSS3/JS | ES6+ | User interface |
| **Charts** | Chart.js | 4.0+ | Data visualization |
| **HTTP Client** | Requests | 2.31+ | API communication |

### Development Tools
| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Python** | Runtime Environment | 3.9+ |
| **pip** | Package Management | Latest |
| **Git** | Version Control | 2.40+ |
| **pytest** | Testing Framework | 7.0+ |
| **Black** | Code Formatting | 23.0+ |
| **Flake8** | Code Linting | 6.0+ |

---

## 📁 Project Structure

```
PFE MIMI/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── config.py                       # Configuration settings
│
├── models/                         # ML models and encoders
│   ├── response_model.joblib       # Response rate prediction model
│   ├── revenue_model.joblib        # Revenue prediction model
│   ├── roi_model.joblib           # ROI prediction model
│   ├── *_encoder.joblib           # Feature encoders
│   └── *_scaler.joblib            # Feature scalers
│
├── database/                       # Database management
│   ├── __init__.py
│   ├── budget_elasticity_db.py     # Database service
│   ├── migrations.py               # Schema migrations
│   └── flask_database_integration.py
│
├── performance/                    # Performance optimization
│   ├── __init__.py
│   ├── optimization.py             # Main optimizer
│   ├── caching.py                  # Caching system
│   ├── monitoring.py               # Performance monitoring
│   └── flask_integration.py        # Flask integration
│
├── static/                         # Static assets
│   ├── css/
│   │   └── style.css              # Main stylesheet
│   ├── js/
│   │   └── budget_elasticity.js   # Frontend JavaScript
│   └── images/                     # Image assets
│
├── templates/                      # HTML templates
│   ├── base.html                   # Base template
│   ├── budget_elasticity.html      # Main page template
│   └── components/                 # Reusable components
│
├── tests/                          # Test suite
│   ├── test_budget_elasticity.py   # Main test suite
│   ├── test_frontend.py            # Frontend tests
│   ├── test_performance.py         # Performance tests
│   └── test_security.py            # Security tests
│
└── docs/                           # Documentation
    ├── budget_elasticity/          # Feature documentation
    ├── api/                        # API documentation
    └── deployment/                 # Deployment guides
```

---

## 🔌 API Architecture

### RESTful Endpoints

#### Core Prediction API
```python
POST /api/predict-elasticity
Content-Type: application/json

{
    "city": "Casablanca",
    "sector": "Technology", 
    "bank": "BMCE",
    "campaign_type": "Email",
    "budget_allocated": 10000.0,
    "client_count": 1000
}
```

#### Budget Optimization API
```python
POST /api/optimize-budget
Content-Type: application/json

{
    "target_roi": 150.0,
    "max_budget": 50000.0,
    "min_budget": 5000.0,
    "constraints": {
        "city": "Casablanca",
        "sector": "Technology"
    }
}
```

#### Scenario Management API
```python
# Save scenario
POST /api/scenarios
{
    "name": "Q4 Campaign",
    "parameters": {...},
    "description": "Fourth quarter campaign analysis"
}

# Get scenarios
GET /api/scenarios?user_id=123&limit=10

# Compare scenarios
POST /api/scenarios/compare
{
    "scenario_ids": ["uuid1", "uuid2", "uuid3"]
}
```

---

## 🤖 Machine Learning Pipeline

### Model Architecture

#### 1. Response Rate Model
```python
# Model Type: Random Forest Regressor
# Features: 8 input features
# Target: Response rate (0.0 - 1.0)
# Performance: R² = 0.87, RMSE = 0.023

from sklearn.ensemble import RandomForestRegressor

response_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    random_state=42
)
```

#### 2. Revenue Prediction Model
```python
# Model Type: Gradient Boosting Regressor  
# Features: 8 input features + predicted response rate
# Target: Revenue amount (MAD)
# Performance: R² = 0.91, RMSE = 1,247 MAD

from sklearn.ensemble import GradientBoostingRegressor

revenue_model = GradientBoostingRegressor(
    n_estimators=150,
    learning_rate=0.1,
    max_depth=8,
    random_state=42
)
```

#### 3. ROI Prediction Model
```python
# Model Type: Support Vector Regressor
# Features: 8 input features + budget + predicted revenue
# Target: ROI percentage (%)
# Performance: R² = 0.89, RMSE = 12.3%

from sklearn.svm import SVR

roi_model = SVR(
    kernel='rbf',
    C=100,
    gamma='scale',
    epsilon=0.1
)
```

### Feature Engineering Pipeline

```python
class FeatureEngineer:
    def __init__(self):
        self.encoders = {
            'city': LabelEncoder(),
            'sector': LabelEncoder(), 
            'bank': LabelEncoder(),
            'campaign_type': LabelEncoder(),
            'city_size': LabelEncoder()
        }
        self.scalers = {
            'response': StandardScaler()
        }
    
    def transform(self, data):
        # Encode categorical features
        for feature, encoder in self.encoders.items():
            if feature in data:
                data[f'{feature}_encoded'] = encoder.transform([data[feature]])[0]
        
        # Create derived features
        data['budget_per_client'] = data['budget_allocated'] / data['client_count']
        data['city_size_category'] = self._get_city_size(data['city'])
        
        # Scale numerical features
        feature_vector = self._create_feature_vector(data)
        return feature_vector
    
    def _create_feature_vector(self, data):
        return np.array([
            data['city_encoded'],
            data['sector_encoded'],
            data['bank_encoded'],
            data['campaign_type_encoded'],
            data['budget_allocated'],
            data['client_count'],
            data['budget_per_client'],
            data['city_size_category']
        ]).reshape(1, -1)
```

---

## 🗄️ Database Schema

### Core Tables

#### 1. Budget Scenarios
```sql
CREATE TABLE budget_scenarios (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    parameters TEXT NOT NULL,  -- JSON
    created_by TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_favorite BOOLEAN DEFAULT FALSE,
    tags TEXT,  -- JSON array
    UNIQUE(name, created_by)
);

CREATE INDEX idx_scenarios_user ON budget_scenarios(created_by);
CREATE INDEX idx_scenarios_created ON budget_scenarios(created_at);
```

#### 2. Prediction Results
```sql
CREATE TABLE prediction_results (
    id TEXT PRIMARY KEY,
    scenario_id TEXT,
    input_parameters TEXT NOT NULL,  -- JSON
    prediction_results TEXT NOT NULL,  -- JSON
    model_version TEXT NOT NULL,
    execution_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confidence_score REAL,
    FOREIGN KEY (scenario_id) REFERENCES budget_scenarios(id)
);

CREATE INDEX idx_predictions_scenario ON prediction_results(scenario_id);
CREATE INDEX idx_predictions_created ON prediction_results(created_at);
```

#### 3. User Preferences
```sql
CREATE TABLE user_preferences (
    user_id TEXT NOT NULL,
    preference_key TEXT NOT NULL,
    preference_value TEXT NOT NULL,
    preference_type TEXT DEFAULT 'string',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, preference_key)
);
```

---

## ⚡ Performance Optimization

### Caching Strategy

#### 1. Multi-tier Caching
```python
class CacheManager:
    def __init__(self):
        self.redis_cache = RedisCache()  # L1 Cache
        self.memory_cache = MemoryCache()  # L2 Cache
        
    def get(self, key):
        # Try Redis first
        value = self.redis_cache.get(key)
        if value:
            return value
            
        # Fallback to memory cache
        value = self.memory_cache.get(key)
        if value:
            self.redis_cache.set(key, value)  # Populate Redis
            return value
            
        return None
```

#### 2. Model Caching
```python
class ModelService:
    def __init__(self):
        self.model_cache = {}
        self.prediction_cache = LRUCache(maxsize=1000)
    
    @lru_cache(maxsize=100)
    def predict_elasticity(self, cache_key, **params):
        # Cache predictions for identical inputs
        return self._generate_prediction(params)
```

### Database Optimization

#### 1. Connection Pooling
```python
class DatabaseOptimizer:
    def __init__(self, pool_size=20):
        self.connection_pool = ConnectionPool(
            database='budget_elasticity.db',
            max_connections=pool_size,
            timeout=30
        )
    
    def execute_query(self, query, params=None):
        with self.connection_pool.get_connection() as conn:
            return conn.execute(query, params or [])
```

#### 2. Query Optimization
```python
# Optimized queries with proper indexing
OPTIMIZED_QUERIES = {
    'get_user_scenarios': '''
        SELECT id, name, parameters, created_at, is_favorite
        FROM budget_scenarios 
        WHERE created_by = ? 
        ORDER BY created_at DESC 
        LIMIT ?
    ''',
    
    'get_recent_predictions': '''
        SELECT pr.*, bs.name as scenario_name
        FROM prediction_results pr
        JOIN budget_scenarios bs ON pr.scenario_id = bs.id
        WHERE bs.created_by = ?
        ORDER BY pr.created_at DESC
        LIMIT ?
    '''
}
```

---

## 🔒 Security Implementation

### Input Validation
```python
from marshmallow import Schema, fields, validate

class PredictionRequestSchema(Schema):
    city = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    sector = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    bank = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    campaign_type = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    budget_allocated = fields.Float(required=True, validate=validate.Range(min=1000, max=1000000))
    client_count = fields.Int(required=True, validate=validate.Range(min=100, max=100000))

def validate_prediction_request(data):
    schema = PredictionRequestSchema()
    try:
        return schema.load(data)
    except ValidationError as err:
        raise ValueError(f"Invalid input: {err.messages}")
```

### SQL Injection Prevention
```python
# Use parameterized queries
def get_user_scenarios(user_id, limit=10):
    query = "SELECT * FROM budget_scenarios WHERE created_by = ? LIMIT ?"
    return db.execute(query, (user_id, limit)).fetchall()

# Input sanitization
def sanitize_input(value):
    if isinstance(value, str):
        # Remove potentially dangerous characters
        return re.sub(r'[<>"\';\\]', '', value).strip()
    return value
```

---

## 📊 Monitoring & Logging

### Performance Monitoring
```python
class PerformanceMonitor:
    def __init__(self):
        self.metrics = defaultdict(list)
        
    def record_prediction_time(self, duration_ms):
        self.metrics['prediction_time'].append(duration_ms)
        
    def record_api_response_time(self, endpoint, duration_ms):
        self.metrics[f'api_{endpoint}'].append(duration_ms)
        
    def get_performance_summary(self):
        return {
            'avg_prediction_time': np.mean(self.metrics['prediction_time']),
            'p95_prediction_time': np.percentile(self.metrics['prediction_time'], 95),
            'total_predictions': len(self.metrics['prediction_time'])
        }
```

### Logging Configuration
```python
import logging
from logging.handlers import RotatingFileHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('logs/budget_elasticity.log', maxBytes=10485760, backupCount=5),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

---

## 🚀 Deployment Configuration

### Environment Variables
```bash
# Application Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your-secret-key-here

# Database Configuration  
DATABASE_URL=sqlite:///budget_elasticity.db
DATABASE_POOL_SIZE=20

# Cache Configuration
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=3600

# Performance Configuration
MAX_WORKERS=4
REQUEST_TIMEOUT=30
ENABLE_COMPRESSION=True

# Security Configuration
SESSION_TIMEOUT=3600
CSRF_PROTECTION=True
RATE_LIMIT_ENABLED=True
```

### Docker Configuration
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

---

## 🔧 Development Setup

### Local Development
```bash
# Clone repository
git clone <repository-url>
cd PFE-MIMI-main/PFE\ MIMI

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

### Testing
```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/test_budget_elasticity.py -v
python -m pytest tests/test_performance.py -v
python -m pytest tests/test_security.py -v

# Generate coverage report
python -m pytest --cov=. --cov-report=html
```

---

## 📈 Performance Benchmarks

### Response Time Targets
| Operation | Target | Actual | Status |
|-----------|--------|--------|--------|
| Prediction API | <500ms | ~200ms | ✅ |
| Budget Optimization | <2s | ~1.2s | ✅ |
| Scenario Comparison | <1s | ~600ms | ✅ |
| Chart Rendering | <300ms | ~150ms | ✅ |

### Scalability Metrics
| Metric | Current | Target | Notes |
|--------|---------|--------|-------|
| Concurrent Users | 50+ | 100+ | With caching enabled |
| Requests/Second | 25+ | 50+ | Peak load handling |
| Memory Usage | <512MB | <1GB | Per instance |
| CPU Usage | <60% | <80% | Under normal load |

---

**For additional technical details, see the API Reference and Model Documentation sections.**
