# 🔌 Budget Elasticity API Reference

## Overview

The Budget Elasticity API provides programmatic access to budget optimization and prediction capabilities. All endpoints follow RESTful conventions and return JSON responses.

**Base URL**: `http://localhost:5000/api`  
**Authentication**: Session-based (login required)  
**Content-Type**: `application/json`  
**Rate Limiting**: 100 requests per minute per user

---

## 🔐 Authentication

### Login
```http
POST /auth/login
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

**Response:**
```json
{
    "success": true,
    "message": "Login successful",
    "user": {
        "id": "user123",
        "username": "your_username",
        "role": "analyst"
    }
}
```

### Logout
```http
POST /auth/logout
```

---

## 📊 Prediction Endpoints

### 1. Predict Campaign Elasticity

Generate predictions for campaign performance based on budget and parameters.

```http
POST /api/predict-elasticity
Content-Type: application/json
```

**Request Body:**
```json
{
    "city": "Casablanca",
    "sector": "Technology",
    "bank": "BMCE",
    "campaign_type": "Email",
    "budget_allocated": 10000.0,
    "client_count": 1000
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "response_rate": 3.2,
        "predicted_revenue": 18500.0,
        "roi_percentage": 85.0,
        "confidence_score": 92.5,
        "execution_time_ms": 245,
        "model_version": "v2.1.0"
    },
    "metadata": {
        "prediction_id": "pred_abc123",
        "timestamp": "2024-01-15T10:30:00Z",
        "cache_hit": false
    }
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/predict-elasticity \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Casablanca",
    "sector": "Technology", 
    "bank": "BMCE",
    "campaign_type": "Email",
    "budget_allocated": 10000.0,
    "client_count": 1000
  }'
```

**Python Example:**
```python
import requests

url = "http://localhost:5000/api/predict-elasticity"
data = {
    "city": "Casablanca",
    "sector": "Technology",
    "bank": "BMCE", 
    "campaign_type": "Email",
    "budget_allocated": 10000.0,
    "client_count": 1000
}

response = requests.post(url, json=data)
result = response.json()

print(f"ROI: {result['data']['roi_percentage']}%")
print(f"Revenue: {result['data']['predicted_revenue']} MAD")
```

### 2. Batch Predictions

Process multiple prediction requests in a single API call.

```http
POST /api/predict-elasticity/batch
Content-Type: application/json
```

**Request Body:**
```json
{
    "predictions": [
        {
            "id": "scenario_1",
            "city": "Casablanca",
            "sector": "Technology",
            "bank": "BMCE",
            "campaign_type": "Email",
            "budget_allocated": 10000.0,
            "client_count": 1000
        },
        {
            "id": "scenario_2", 
            "city": "Rabat",
            "sector": "Finance",
            "bank": "BMCI",
            "campaign_type": "SMS",
            "budget_allocated": 15000.0,
            "client_count": 1500
        }
    ]
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "results": [
            {
                "id": "scenario_1",
                "response_rate": 3.2,
                "predicted_revenue": 18500.0,
                "roi_percentage": 85.0,
                "confidence_score": 92.5
            },
            {
                "id": "scenario_2",
                "response_rate": 2.8,
                "predicted_revenue": 22100.0,
                "roi_percentage": 47.3,
                "confidence_score": 88.2
            }
        ],
        "summary": {
            "total_predictions": 2,
            "avg_execution_time_ms": 180,
            "cache_hits": 0
        }
    }
}
```

---

## 🎯 Optimization Endpoints

### 1. Optimize Budget

Find the optimal budget allocation for a target ROI.

```http
POST /api/optimize-budget
Content-Type: application/json
```

**Request Body:**
```json
{
    "target_roi": 150.0,
    "max_budget": 50000.0,
    "min_budget": 5000.0,
    "constraints": {
        "city": "Casablanca",
        "sector": "Technology",
        "bank": "BMCE",
        "campaign_type": "Email",
        "client_count": 1000
    },
    "optimization_method": "gradient_descent"
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "optimal_budget": 28500.0,
        "predicted_roi": 152.3,
        "predicted_revenue": 43405.5,
        "predicted_response_rate": 4.1,
        "confidence_score": 89.7,
        "iterations": 15,
        "convergence_achieved": true
    },
    "alternatives": [
        {
            "budget": 25000.0,
            "roi": 148.2,
            "revenue": 37050.0,
            "confidence": 91.2
        },
        {
            "budget": 32000.0,
            "roi": 154.1,
            "revenue": 49312.0,
            "confidence": 87.3
        }
    ]
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/optimize-budget \
  -H "Content-Type: application/json" \
  -d '{
    "target_roi": 150.0,
    "max_budget": 50000.0,
    "min_budget": 5000.0,
    "constraints": {
        "city": "Casablanca",
        "sector": "Technology",
        "bank": "BMCE",
        "campaign_type": "Email",
        "client_count": 1000
    }
  }'
```

### 2. Multi-Objective Optimization

Optimize for multiple objectives simultaneously.

```http
POST /api/optimize-multi-objective
Content-Type: application/json
```

**Request Body:**
```json
{
    "objectives": {
        "roi": {"target": 150.0, "weight": 0.6},
        "response_rate": {"target": 4.0, "weight": 0.4}
    },
    "constraints": {
        "max_budget": 50000.0,
        "min_budget": 5000.0,
        "city": "Casablanca",
        "sector": "Technology"
    }
}
```

---

## 📋 Scenario Management

### 1. Save Scenario

Save a prediction scenario for future reference.

```http
POST /api/scenarios
Content-Type: application/json
```

**Request Body:**
```json
{
    "name": "Q4 Technology Campaign",
    "description": "Fourth quarter technology sector campaign analysis",
    "parameters": {
        "city": "Casablanca",
        "sector": "Technology",
        "bank": "BMCE",
        "campaign_type": "Email",
        "budget_allocated": 10000.0,
        "client_count": 1000
    },
    "tags": ["Q4", "technology", "email"],
    "is_favorite": false
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "scenario_id": "scenario_abc123",
        "name": "Q4 Technology Campaign",
        "created_at": "2024-01-15T10:30:00Z",
        "url": "/api/scenarios/scenario_abc123"
    }
}
```

### 2. Get User Scenarios

Retrieve saved scenarios for the current user.

```http
GET /api/scenarios?limit=10&offset=0&tag=technology&favorite=true
```

**Response:**
```json
{
    "success": true,
    "data": {
        "scenarios": [
            {
                "id": "scenario_abc123",
                "name": "Q4 Technology Campaign",
                "description": "Fourth quarter technology sector campaign analysis",
                "parameters": {...},
                "tags": ["Q4", "technology", "email"],
                "is_favorite": true,
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z"
            }
        ],
        "pagination": {
            "total": 25,
            "limit": 10,
            "offset": 0,
            "has_more": true
        }
    }
}
```

### 3. Compare Scenarios

Compare multiple scenarios side-by-side.

```http
POST /api/scenarios/compare
Content-Type: application/json
```

**Request Body:**
```json
{
    "scenario_ids": ["scenario_abc123", "scenario_def456", "scenario_ghi789"],
    "metrics": ["roi_percentage", "predicted_revenue", "response_rate"]
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "comparison": [
            {
                "scenario_id": "scenario_abc123",
                "name": "Q4 Technology Campaign",
                "metrics": {
                    "roi_percentage": 85.0,
                    "predicted_revenue": 18500.0,
                    "response_rate": 3.2
                }
            },
            {
                "scenario_id": "scenario_def456", 
                "name": "Q4 Finance Campaign",
                "metrics": {
                    "roi_percentage": 92.3,
                    "predicted_revenue": 21450.0,
                    "response_rate": 2.8
                }
            }
        ],
        "summary": {
            "best_roi": "scenario_def456",
            "best_revenue": "scenario_def456",
            "best_response_rate": "scenario_abc123"
        }
    }
}
```

---

## 📈 Analytics Endpoints

### 1. Get Chart Data

Retrieve data for specific chart visualizations.

```http
GET /api/charts/elasticity-curve?city=Casablanca&sector=Technology&bank=BMCE&campaign_type=Email&client_count=1000
```

**Response:**
```json
{
    "success": true,
    "data": {
        "chart_type": "elasticity_curve",
        "data_points": [
            {"budget": 5000, "response_rate": 2.1, "roi": 45.2},
            {"budget": 10000, "response_rate": 3.2, "roi": 85.0},
            {"budget": 15000, "response_rate": 4.1, "roi": 112.3},
            {"budget": 20000, "response_rate": 4.7, "roi": 98.5}
        ],
        "metadata": {
            "optimal_budget": 17500,
            "max_roi": 115.7,
            "diminishing_returns_point": 18000
        }
    }
}
```

### 2. Export Data

Export prediction results in various formats.

```http
POST /api/export
Content-Type: application/json
```

**Request Body:**
```json
{
    "format": "excel",
    "data_type": "scenario_comparison",
    "scenario_ids": ["scenario_abc123", "scenario_def456"],
    "include_charts": true,
    "filename": "Q4_Campaign_Analysis"
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "download_url": "/api/downloads/export_xyz789.xlsx",
        "filename": "Q4_Campaign_Analysis.xlsx",
        "file_size": 245760,
        "expires_at": "2024-01-15T11:30:00Z"
    }
}
```

---

## 🔧 System Endpoints

### 1. Health Check

Check system status and availability.

```http
GET /api/health
```

**Response:**
```json
{
    "success": true,
    "data": {
        "status": "healthy",
        "timestamp": "2024-01-15T10:30:00Z",
        "version": "2.1.0",
        "uptime_seconds": 86400,
        "services": {
            "database": "healthy",
            "cache": "healthy", 
            "ml_models": "healthy"
        }
    }
}
```

### 2. Performance Metrics

Get system performance metrics.

```http
GET /api/performance/metrics
```

**Response:**
```json
{
    "success": true,
    "data": {
        "response_times": {
            "avg_prediction_ms": 245,
            "p95_prediction_ms": 450,
            "p99_prediction_ms": 680
        },
        "throughput": {
            "requests_per_minute": 45,
            "predictions_per_hour": 2700
        },
        "cache_performance": {
            "hit_rate": 0.73,
            "miss_rate": 0.27,
            "total_requests": 15420
        },
        "system_resources": {
            "cpu_usage_percent": 35.2,
            "memory_usage_mb": 412,
            "disk_usage_percent": 23.1
        }
    }
}
```

---

## ❌ Error Handling

### Error Response Format
```json
{
    "success": false,
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid input parameters",
        "details": {
            "budget_allocated": ["Must be between 1000 and 1000000"],
            "client_count": ["Must be a positive integer"]
        },
        "timestamp": "2024-01-15T10:30:00Z",
        "request_id": "req_abc123"
    }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid input parameters |
| `AUTHENTICATION_REQUIRED` | 401 | User not authenticated |
| `INSUFFICIENT_PERMISSIONS` | 403 | User lacks required permissions |
| `RESOURCE_NOT_FOUND` | 404 | Requested resource doesn't exist |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `MODEL_UNAVAILABLE` | 503 | ML model service unavailable |
| `INTERNAL_ERROR` | 500 | Unexpected server error |

---

## 📊 Rate Limiting

### Limits by Endpoint

| Endpoint | Limit | Window |
|----------|-------|--------|
| `/api/predict-elasticity` | 60 requests | 1 minute |
| `/api/optimize-budget` | 20 requests | 1 minute |
| `/api/scenarios/*` | 100 requests | 1 minute |
| `/api/charts/*` | 200 requests | 1 minute |

### Rate Limit Headers
```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1642248600
```

---

## 🔍 Request/Response Examples

### JavaScript (Fetch API)
```javascript
async function predictElasticity(params) {
    try {
        const response = await fetch('/api/predict-elasticity', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(params)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        return result.data;
    } catch (error) {
        console.error('Prediction failed:', error);
        throw error;
    }
}

// Usage
const prediction = await predictElasticity({
    city: 'Casablanca',
    sector: 'Technology',
    bank: 'BMCE',
    campaign_type: 'Email',
    budget_allocated: 10000.0,
    client_count: 1000
});

console.log(`ROI: ${prediction.roi_percentage}%`);
```

### Python (Requests)
```python
import requests
from typing import Dict, Any

class BudgetElasticityAPI:
    def __init__(self, base_url: str = "http://localhost:5000/api"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def predict_elasticity(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate elasticity prediction."""
        response = self.session.post(
            f"{self.base_url}/predict-elasticity",
            json=params
        )
        response.raise_for_status()
        return response.json()['data']
    
    def optimize_budget(self, target_roi: float, constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Find optimal budget for target ROI."""
        payload = {
            "target_roi": target_roi,
            "max_budget": constraints.get("max_budget", 50000),
            "min_budget": constraints.get("min_budget", 5000),
            "constraints": constraints
        }
        
        response = self.session.post(
            f"{self.base_url}/optimize-budget",
            json=payload
        )
        response.raise_for_status()
        return response.json()['data']

# Usage
api = BudgetElasticityAPI()

prediction = api.predict_elasticity({
    "city": "Casablanca",
    "sector": "Technology", 
    "bank": "BMCE",
    "campaign_type": "Email",
    "budget_allocated": 10000.0,
    "client_count": 1000
})

print(f"ROI: {prediction['roi_percentage']}%")
print(f"Revenue: {prediction['predicted_revenue']} MAD")
```

---

## 📚 SDK and Libraries

### Official Python SDK
```bash
pip install mimi-budget-elasticity-sdk
```

```python
from mimi_sdk import BudgetElasticityClient

client = BudgetElasticityClient(api_key="your_api_key")
result = client.predict(city="Casablanca", sector="Technology", ...)
```

### JavaScript SDK
```bash
npm install @mimi/budget-elasticity-js
```

```javascript
import { BudgetElasticityClient } from '@mimi/budget-elasticity-js';

const client = new BudgetElasticityClient({ apiKey: 'your_api_key' });
const result = await client.predict({ city: 'Casablanca', ... });
```

---

## 🧪 Testing the API

### Postman Collection
Import our Postman collection for easy API testing:
```json
{
    "info": {
        "name": "MIMI Budget Elasticity API",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "item": [
        {
            "name": "Predict Elasticity",
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": "{\n  \"city\": \"Casablanca\",\n  \"sector\": \"Technology\",\n  \"bank\": \"BMCE\",\n  \"campaign_type\": \"Email\",\n  \"budget_allocated\": 10000.0,\n  \"client_count\": 1000\n}"
                },
                "url": {
                    "raw": "{{base_url}}/api/predict-elasticity",
                    "host": ["{{base_url}}"],
                    "path": ["api", "predict-elasticity"]
                }
            }
        }
    ],
    "variable": [
        {
            "key": "base_url",
            "value": "http://localhost:5000"
        }
    ]
}
```

### API Testing Script
```bash
#!/bin/bash
# test_api.sh - Quick API testing script

BASE_URL="http://localhost:5000/api"

echo "Testing Budget Elasticity API..."

# Test health endpoint
echo "1. Health Check:"
curl -s "$BASE_URL/health" | jq '.'

# Test prediction endpoint
echo -e "\n2. Prediction Test:"
curl -s -X POST "$BASE_URL/predict-elasticity" \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Casablanca",
    "sector": "Technology",
    "bank": "BMCE",
    "campaign_type": "Email",
    "budget_allocated": 10000.0,
    "client_count": 1000
  }' | jq '.'

echo -e "\nAPI testing complete!"
```

---

## 📖 Changelog

### Version 2.1.0 (Current)
- ✅ Added multi-objective optimization endpoint
- ✅ Enhanced scenario comparison with summary statistics
- ✅ Improved error handling and validation
- ✅ Added batch prediction support
- ✅ Performance optimizations and caching

### Version 2.0.0
- ✅ Complete API redesign with RESTful conventions
- ✅ Added scenario management endpoints
- ✅ Implemented rate limiting and authentication
- ✅ Enhanced chart data endpoints
- ✅ Added export functionality

### Version 1.0.0
- ✅ Initial API release
- ✅ Basic prediction endpoints
- ✅ Simple budget optimization
- ✅ Core functionality implementation

---

**For more examples and advanced usage, see the [Technical Documentation](technical_documentation.md) and [User Guide](budget_elasticity_user_guide.md).**
