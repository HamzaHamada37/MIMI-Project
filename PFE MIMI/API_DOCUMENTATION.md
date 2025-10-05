# 🚀 Budget Elasticity API Documentation

## 📋 **API Overview**

The Budget Elasticity API provides comprehensive endpoints for marketing budget analysis, optimization, and reporting. All endpoints follow RESTful design principles with JSON request/response format.

**Base URL**: `http://localhost:5000/api/`  
**API Version**: `v1`  
**Authentication**: Session-based authentication required  
**Content-Type**: `application/json`

---

## 🔐 **Authentication**

All API endpoints require session-based authentication. Users must first login through the web interface at `/login` before accessing API endpoints.

**Authentication Error Response**:
```json
{
    "success": false,
    "error": "Authentication required",
    "code": "AUTH_REQUIRED"
}
```

---

## ⚡ **Rate Limiting**

API endpoints are protected with rate limiting to ensure fair usage:

- **Default**: 200 requests per day, 50 per hour
- **Predict Elasticity**: 20 per minute
- **Optimize Budget**: 10 per minute  
- **Segment Analysis**: 30 per minute
- **Historical Performance**: 20 per minute
- **Export Analysis**: 5 per minute

---

## 📊 **API Endpoints**

### 1. **Predict Elasticity** - `/api/predict-elasticity`

**Method**: `POST`  
**Rate Limit**: 20 per minute  
**Description**: Predict response rates and ROI for budget changes

**Request Body**:
```json
{
    "city": "Casablanca",
    "sector": "Technology",
    "bank": "BMCE", 
    "campaign_type": "Email",
    "budget_allocated": 5000.0,
    "client_count": 1000
}
```

**Required Fields**:
- `city`: Valid Moroccan city (Casablanca, Rabat, Marrakech, Fes, Tangier, Agadir, Meknes, Oujda)
- `sector`: Business sector (Technology, Healthcare, Finance, Education, Retail, Manufacturing)
- `bank`: Partner bank (BMCE, Attijariwafa, BCP, CIH, CDM, SGMB)
- `campaign_type`: Campaign type (Email, SMS, Social Media, Direct Mail, Phone Call)
- `budget_allocated`: Budget amount (1 - 1,000,000)
- `client_count`: Number of clients (1 - 100,000)

**Success Response** (200):
```json
{
    "success": true,
    "predictions": {
        "response_rate": 0.15,
        "revenue_generated": 12500.0,
        "roi": 1.5,
        "elasticity_analysis": [...],
        "segment_comparison": {...},
        "budget_allocation": {...},
        "time_series": {...}
    },
    "metadata": {
        "timestamp": "2024-01-01T12:00:00",
        "model_version": "1.0",
        "processing_time_ms": 150,
        "api_version": "v1",
        "request_id": "abc12345"
    }
}
```

**Error Responses**:
- `400`: Validation errors, missing fields, invalid values
- `500`: ML prediction failed, internal server error

---

### 2. **Optimize Budget** - `/api/optimize-budget`

**Method**: `POST`  
**Rate Limit**: 10 per minute  
**Description**: Calculate optimal budget allocation across channels

**Request Body**:
```json
{
    "total_budget": 50000.0,
    "objectives": ["maximize_roi", "minimize_risk"],
    "constraints": {
        "min_digital_percentage": 30,
        "max_traditional_percentage": 40
    },
    "segments": ["Premium", "Standard", "Basic"]
}
```

**Required Fields**:
- `total_budget`: Total budget to allocate (1 - 10,000,000)
- `objectives`: Array of optimization objectives

**Valid Objectives**:
- `maximize_roi`: Maximize return on investment
- `minimize_risk`: Minimize campaign risk
- `maximize_reach`: Maximize audience reach
- `minimize_cost`: Minimize cost per acquisition

**Success Response** (200):
```json
{
    "success": true,
    "optimization": {
        "optimal_allocation": {
            "Digital Marketing": {
                "amount": 20000,
                "percentage": 40,
                "expected_roi": 0.28,
                "risk_level": "Medium",
                "confidence": 0.85
            }
        },
        "expected_metrics": {
            "total_roi": 0.28,
            "risk_score": 0.15,
            "confidence_level": 0.85,
            "projected_revenue": 64000.0
        },
        "recommendations": [...],
        "segments_analysis": {...}
    },
    "metadata": {...}
}
```

---

### 3. **Segment Analysis** - `/api/segment-analysis`

**Method**: `GET`  
**Rate Limit**: 30 per minute  
**Description**: Retrieve client segment performance data

**Query Parameters**:
- `segments`: Comma-separated list of segments (optional)
- `metrics`: Comma-separated list of metrics (optional)
- `date_range`: Number of days to look back (1-365, default: 90)

**Example Request**:
```
GET /api/segment-analysis?segments=Premium,Standard&metrics=roi,response_rate&date_range=30
```

**Available Segments**: Premium, Standard, Basic, Enterprise, SMB  
**Available Metrics**: roi, response_rate, revenue_per_client, conversion_rate, churn_rate, lifetime_value

**Success Response** (200):
```json
{
    "success": true,
    "segments": {
        "Premium": {
            "performance_metrics": {
                "roi": 0.285,
                "response_rate": 0.187,
                "revenue_per_client": 856.32
            },
            "trends": {
                "roi": [
                    {"date": "2024-01-01", "value": 0.275},
                    {"date": "2024-01-02", "value": 0.291}
                ]
            },
            "recommendations": [...],
            "sample_size": 2847,
            "confidence_level": 0.92,
            "last_updated": "2024-01-01T12:00:00"
        }
    },
    "metadata": {...}
}
```

---

### 4. **Historical Performance** - `/api/historical-performance`

**Method**: `GET`  
**Rate Limit**: 20 per minute  
**Description**: Get historical campaign performance data

**Query Parameters**:
- `start_date`: Start date in YYYY-MM-DD format (optional)
- `end_date`: End date in YYYY-MM-DD format (optional)
- `campaign_types`: Comma-separated list of campaign types (optional)
- `cities`: Comma-separated list of cities (optional)
- `limit`: Number of records to return (1-1000, default: 100)

**Example Request**:
```
GET /api/historical-performance?start_date=2024-01-01&end_date=2024-12-31&limit=50&campaign_types=Email,SMS
```

**Success Response** (200):
```json
{
    "success": true,
    "historical_data": {
        "campaigns": [
            {
                "campaign_id": "CAMP_0001",
                "date": "2024-01-15",
                "campaign_type": "Email",
                "city": "Casablanca",
                "sector": "Technology",
                "budget_allocated": 5000.0,
                "client_count": 1200,
                "response_rate": 0.1847,
                "revenue_generated": 12750.0,
                "roi": 1.55,
                "conversion_rate": 0.0923
            }
        ],
        "summary_statistics": {
            "total_campaigns": 50,
            "total_budget": 250000.0,
            "total_revenue": 387500.0,
            "average_roi": 0.285,
            "average_response_rate": 0.167,
            "best_performing_campaign": "CAMP_0023",
            "date_range": {
                "start": "2024-01-01",
                "end": "2024-12-31",
                "days": 365
            }
        },
        "trends": {...}
    },
    "metadata": {...}
}
```

---

### 5. **Export Analysis** - `/api/export-analysis`

**Method**: `POST`  
**Rate Limit**: 5 per minute  
**Description**: Generate downloadable analysis reports

**Request Body**:
```json
{
    "export_type": "comprehensive_report",
    "format": "json",
    "include_charts": true,
    "date_range": {
        "start": "2024-01-01",
        "end": "2024-12-31"
    },
    "segments": ["Premium", "Standard"],
    "custom_parameters": {}
}
```

**Required Fields**:
- `export_type`: Type of report to generate

**Valid Export Types**:
- `comprehensive_report`: Complete budget elasticity analysis
- `segment_analysis`: Segment performance analysis
- `budget_optimization`: Budget optimization results
- `historical_summary`: Historical performance summary

**Valid Formats**: json, csv, pdf, excel

**Success Response** (200):
```json
{
    "success": true,
    "export": {
        "file_name": "comprehensive_report_20240101_120000.json",
        "download_url": "/api/download/abc123def456",
        "file_size": 15420,
        "format": "json",
        "expires_at": "2024-01-02T12:00:00Z",
        "includes_charts": true,
        "data": {...}
    },
    "metadata": {...}
}
```

---

### 6. **API Documentation** - `/api/docs`

**Method**: `GET`  
**Rate Limit**: None  
**Description**: Get comprehensive API documentation

**Success Response** (200):
```json
{
    "api_version": "v1",
    "base_url": "http://localhost:5000/api/",
    "authentication": "Session-based authentication required",
    "rate_limits": {...},
    "endpoints": {...},
    "error_codes": {...}
}
```

---

## ❌ **Error Handling**

All API endpoints return consistent error responses with the following format:

```json
{
    "success": false,
    "error": "Human-readable error message",
    "code": "ERROR_CODE",
    "additional_info": {}
}
```

**Common Error Codes**:
- `AUTH_REQUIRED`: Authentication required
- `INVALID_CONTENT_TYPE`: Content-Type must be application/json
- `NO_DATA`: No JSON data provided
- `MISSING_FIELDS`: Required fields are missing
- `VALIDATION_ERROR`: Input validation failed
- `PREDICTION_FAILED`: ML prediction failed
- `INTERNAL_ERROR`: Internal server error
- `INVALID_DATE_RANGE`: Date range validation failed
- `INVALID_PARAMETERS`: Query parameter validation failed

---

## 🧪 **Testing**

Run the comprehensive test suite:

```bash
# Run all tests
python -m pytest test_api_endpoints.py -v

# Run specific test
python -m pytest test_api_endpoints.py::TestAPIEndpoints::test_predict_elasticity_success -v

# Run tests with coverage
python -m pytest test_api_endpoints.py --cov=app --cov-report=html
```

**Test Coverage**:
- ✅ Authentication and authorization
- ✅ Input validation and sanitization  
- ✅ Rate limiting functionality
- ✅ Error handling and response formats
- ✅ Success scenarios for all endpoints
- ✅ Edge cases and boundary conditions

---

## 📈 **Usage Examples**

### Python Example:
```python
import requests
import json

# Login first
session = requests.Session()
login_data = {'username': 'admin', 'password': 'admin123'}
session.post('http://localhost:5000/login', data=login_data)

# Make API request
prediction_data = {
    'city': 'Casablanca',
    'sector': 'Technology',
    'bank': 'BMCE',
    'campaign_type': 'Email',
    'budget_allocated': 5000.0,
    'client_count': 1000
}

response = session.post(
    'http://localhost:5000/api/predict-elasticity',
    json=prediction_data,
    headers={'Content-Type': 'application/json'}
)

result = response.json()
print(f"ROI Prediction: {result['predictions']['roi']}")
```

### JavaScript Example:
```javascript
// Assuming user is already logged in via web interface
const predictionData = {
    city: 'Casablanca',
    sector: 'Technology',
    bank: 'BMCE',
    campaign_type: 'Email',
    budget_allocated: 5000.0,
    client_count: 1000
};

fetch('/api/predict-elasticity', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify(predictionData)
})
.then(response => response.json())
.then(data => {
    if (data.success) {
        console.log('ROI Prediction:', data.predictions.roi);
    } else {
        console.error('Error:', data.error);
    }
});
```

---

## 🔧 **Implementation Notes**

- **Rate Limiting**: Implemented using Flask-Limiter with Redis backend (optional)
- **Validation**: Comprehensive input validation with detailed error messages
- **Logging**: All API requests and errors are logged for monitoring
- **Caching**: Response caching for improved performance (can be implemented)
- **Security**: Input sanitization and SQL injection prevention
- **Monitoring**: Request tracking and analytics for API usage patterns

**Production Considerations**:
- Use proper API key authentication instead of session-based auth
- Implement request/response compression
- Add API versioning in URL path
- Set up proper CORS headers for cross-origin requests
- Use HTTPS for all API communications
- Implement request/response logging and monitoring
- Add API usage analytics and billing (if applicable)
