# MIMI Marketing ML Page Documentation

## Overview

The Marketing ML Page is an advanced machine learning-powered feature of the MIMI dashboard application that enables users to simulate and optimize marketing budget allocations across different cities, agencies, and sectors. Using a trained RandomForest regression model, it predicts revenue impact based on budget adjustments and provides interactive visualizations for data-driven decision making.

## Features

- **Interactive Budget Simulation**: Adjust marketing budgets for specific city-agency-sector combinations
- **Real-time ML Predictions**: Get instant revenue predictions using trained machine learning models
- **Dynamic Visualizations**: Chart.js-powered interactive charts showing baseline vs predicted revenue
- **KPI Dashboard**: Real-time metrics including total budget, predicted revenue, profit, and ROI
- **Group Management**: Filter and select from 1,047+ marketing groups across 34 cities, 19 agencies, and 26 sectors
- **Responsive Design**: Mobile-friendly interface with professional MIMI branding

## Setup and Installation

### Prerequisites

- Python 3.9+
- Flask web framework
- Required Python packages (see requirements.txt)

### Installation Steps

1. **Clone the repository and navigate to the project directory:**
   ```bash
   cd Desktop/PFE-MIMI-main
   ```

2. **Install required dependencies:**
   ```bash
   pip install -r "PFE MIMI/requirements.txt"
   ```

3. **Ensure ML artifacts are present:**
   - `models/full_pipeline.joblib` - Trained ML model with preprocessing
   - `data/groups_agg_baseline.csv` - Aggregated marketing groups data
   - `models/model_metadata.json` - Model performance metrics

4. **Start the Flask application:**
   ```bash
   cd "PFE MIMI"
   python app.py
   ```

5. **Access the application:**
   - Open browser to `http://localhost:5000`
   - Login with demo credentials (admin/admin123, user/user123, etc.)
   - Navigate to "ML Marketing" in the main menu

## API Documentation

### Authentication

All ML API endpoints require user authentication. Users must be logged in through the web interface before accessing API endpoints.

### Endpoints

#### GET /api/ml/groups

Retrieves all marketing groups with baseline data and summary statistics.

**Response Format:**
```json
{
  "groups": [
    {
      "city": "TUNIS",
      "agency": "SIEGE",
      "sector": "TRANSPORT",
      "client_count": 100,
      "total_revenue": 50000.0,
      "baseline_budget": 5000.0,
      "avg_revenue": 500.0,
      "std_revenue": 100.0,
      "revenue_per_client": 500.0,
      "budget_per_client": 50.0
    }
  ],
  "summary": {
    "total_groups": 1047,
    "total_clients": 16753,
    "total_revenue": 1656318.57,
    "total_baseline_budget": 165631.86,
    "cities": ["TUNIS", "SFAX", "ARIANA", ...],
    "agencies": ["SIEGE", "SFAX", "SOUSSE", ...],
    "sectors": ["TRANSPORT", "INDUSTRY", "MEDICAL", ...]
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### POST /api/ml/simulate

Simulates marketing budget adjustments and predicts revenue impact.

**Request Format:**
```json
{
  "adjustments": [
    {
      "city": "TUNIS",
      "agency": "SIEGE",
      "sector": "TRANSPORT",
      "budget_multiplier": 1.2
    },
    {
      "city": "SFAX",
      "agency": "SFAX",
      "sector": "INDUSTRY",
      "budget_multiplier": 0.8
    }
  ],
  "margin": 0.2
}
```

**Response Format:**
```json
{
  "groups": [
    {
      "city": "TUNIS",
      "agency": "SIEGE",
      "sector": "TRANSPORT",
      "client_count": 100,
      "total_revenue": 50000.0,
      "baseline_budget": 5000.0,
      "new_budget": 6000.0,
      "pred_revenue": 55000.0,
      "pred_profit": 5000.0,
      "delta_profit": 1000.0
    }
  ],
  "summary": {
    "total_new_budget": 165631.86,
    "total_pred_revenue": 1800000.0,
    "total_pred_profit": 195000.0,
    "total_delta_profit": 30000.0,
    "margin_used": 0.2,
    "adjustments_applied": 2
  },
  "timestamp": "2024-01-15T10:35:00Z"
}
```

## Usage Guide

### Basic Workflow

1. **Login**: Access the application and login with valid credentials
2. **Navigate**: Click "ML Marketing" in the main navigation menu
3. **Select Groups**: Use dropdown filters to select city, agency, and sector
4. **Adjust Budget**: Use the budget multiplier slider (0.5x to 3.0x)
5. **Add Adjustments**: Click "Add Adjustment" to queue budget changes
6. **Run Simulation**: Click "Run Simulation" to get ML predictions
7. **Analyze Results**: Review KPI cards and interactive charts

### Advanced Features

#### Multiple Adjustments
- Add multiple budget adjustments for different marketing groups
- Each adjustment is applied independently
- View all adjustments in the summary list before simulation

#### Profit Margin Configuration
- Adjust profit margin percentage (default: 20%)
- Affects profit calculations across all predictions
- Higher margins show greater profit potential

#### Interactive Charts
- Hover over chart elements for detailed information
- Charts automatically update after each simulation
- Compare baseline vs predicted revenue visually

### Best Practices

1. **Start Small**: Begin with small budget adjustments (±20%) to understand model behavior
2. **Test Scenarios**: Try different combinations of city-agency-sector groups
3. **Monitor ROI**: Focus on adjustments that maximize delta profit
4. **Use Realistic Margins**: Set profit margins based on historical business data
5. **Validate Results**: Cross-reference predictions with business knowledge

## Model Information

### Model Performance
- **Algorithm**: RandomForest Regression
- **Test R² Score**: 0.9845 (98.45% accuracy)
- **RMSE**: 3,325.28
- **Training Data**: 16,753 client records across 1,047 groups

### Key Features
1. **baseline_budget** - Most important predictor
2. **client_count** - Second most important
3. **revenue_per_client** - Derived feature
4. **budget_efficiency** - Revenue/budget ratio
5. **client_size_category** - Categorical grouping
6. **revenue_category** - Revenue tier classification

### Feature Engineering
- Categorical encoding for cities, agencies, sectors
- Derived metrics: revenue_per_client, budget_efficiency
- Size categorization: small (<10), medium (10-50), large (>50) clients
- Revenue tiers: low, medium, high based on quartiles

## Troubleshooting

### Common Issues

#### "Groups data not loaded" Error
- **Cause**: Missing or corrupted `data/groups_agg_baseline.csv`
- **Solution**: Re-run data aggregation script: `python scripts/aggregate_groups.py`

#### "ML artifacts not loaded" Error
- **Cause**: Missing model files in `models/` directory
- **Solution**: Re-train model: `python scripts/train_model.py`

#### Charts Not Displaying
- **Cause**: JavaScript errors or missing Chart.js library
- **Solution**: Check browser console, ensure internet connection for CDN

#### Simulation Returns No Results
- **Cause**: No matching groups for selected criteria
- **Solution**: Verify city-agency-sector combinations exist in data

### Performance Optimization

#### Large Dataset Handling
- Model loads data once at startup for optimal performance
- Consider data pagination for very large datasets (>10,000 groups)
- Use database instead of CSV for production deployments

#### Memory Management
- Model artifacts are cached in memory for fast predictions
- Restart application if memory usage becomes excessive
- Consider model compression for deployment environments

## Development

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test files
python -m pytest tests/test_clean_aggregate.py -v
python -m pytest tests/test_api_simulate.py -v

# Run with coverage
python -m pytest tests/ --cov=scripts --cov=app
```

### Code Structure

```
PFE-MIMI-main/
├── PFE MIMI/
│   ├── app.py                 # Main Flask application
│   ├── templates/
│   │   └── ml_marketing.html  # ML page template
│   └── static/js/
│       └── ml_simulator.js    # Frontend JavaScript
├── data/
│   ├── groups_agg_baseline.csv # Aggregated groups data
│   └── column_map.csv         # Column mapping
├── models/
│   ├── full_pipeline.joblib   # Trained ML model
│   └── model_metadata.json    # Model metrics
├── scripts/
│   ├── clean_clients.py       # Data cleaning
│   ├── aggregate_groups.py    # Data aggregation
│   └── train_model.py         # Model training
└── tests/
    ├── test_clean_aggregate.py # Data pipeline tests
    └── test_api_simulate.py    # API endpoint tests
```

### Contributing

1. Create feature branch: `git checkout -b feature/new-feature`
2. Make changes and add tests
3. Run test suite: `python -m pytest tests/ -v`
4. Commit changes: `git commit -m "Add new feature"`
5. Push branch: `git push origin feature/new-feature`
6. Create pull request

## Support

For technical support or questions:
- Check troubleshooting section above
- Review test files for usage examples
- Examine browser console for JavaScript errors
- Verify all required files are present and accessible

## License

This project is part of the MIMI dashboard application. All rights reserved.
