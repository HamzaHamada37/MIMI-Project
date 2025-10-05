# Campaign Propensity & Simulator Documentation

## Overview

The Campaign Propensity & Simulator is a comprehensive AI-powered feature within the MIMI Flask web application that enables marketing managers to analyze client response propensity and simulate campaign outcomes using machine learning models.

## ⚠️ Important Notice: Synthetic Data

**This simulator uses synthetic data for demonstration purposes only.** The data and predictions are generated using realistic statistical patterns but should **NOT** be used for actual campaign decisions or business planning.

## Features

### 1. Client Propensity Scoring
- AI-powered prediction of client response likelihood
- Filtering by city, sector, age group, and client segment
- Real-time propensity score calculations
- Interactive propensity distribution visualization

### 2. Campaign Simulation
- "What-if" analysis for different budget and targeting scenarios
- Expected responses, revenue, and ROI predictions
- Budget sweep analysis to find optimal allocation
- Segment performance breakdown

### 3. Interactive Visualizations
- Propensity distribution histogram using Chart.js
- Budget impact analysis with dual-axis line charts
- Segment performance comparison cards
- Real-time updates with MIMI color scheme

### 4. Export Capabilities
- JSON export of simulation results
- Top target clients data export
- Campaign configuration backup

## Technical Architecture

### Data Generation
- **Script**: `scripts/generate_campaign_data.py`
- **Output**: `data/synthetic_campaigns.csv`
- **Records**: 25,000 synthetic campaign exposure records
- **Features**: 16 columns including client demographics, campaign details, and outcomes

### Machine Learning Model
- **Script**: `scripts/train_propensity_model.py`
- **Algorithm**: Logistic Regression with balanced class weights
- **Features**: 13 engineered features including log transformations and interactions
- **Performance**: AUC Score ~0.64 (typical for imbalanced response data)
- **Output**: `models/propensity_model.joblib` and `models/propensity_preprocessor.joblib`

### API Endpoints

#### GET /api/ml/propensity
Retrieve propensity scores for filtered clients.

**Query Parameters:**
- `city`: Filter by city (optional)
- `sector`: Filter by sector (optional)
- `age_group`: Filter by age group (optional)
- `client_segment`: Filter by client segment (optional)
- `limit`: Number of results (default: 100, max: 1000)

**Response:**
```json
{
  "success": true,
  "propensity_scores": [
    {
      "client_id": "CLIENT_001234",
      "propensity_score": 0.0856,
      "city": "TUNIS",
      "sector": "SERVICES",
      "client_segment": "Premium",
      "predicted_value": 2500.0
    }
  ],
  "summary": {
    "total_clients": 100,
    "avg_propensity": 0.0124,
    "high_propensity_count": 8
  }
}
```

#### POST /api/ml/simulate
Run campaign simulation with specified parameters.

**Request Body:**
```json
{
  "campaign_budget": 10000.0,
  "campaign_channel": "digital_search",
  "target_city": "TUNIS",
  "target_sector": "SERVICES",
  "target_age_group": "31-45",
  "target_segment": "Premium",
  "budget_range": [5000, 20000],
  "budget_steps": 10
}
```

**Response:**
```json
{
  "success": true,
  "simulation_results": {
    "base_scenario": {
      "campaign_budget": 10000.0,
      "expected_responses": 85,
      "expected_revenue": 127500.0,
      "expected_roi": 2.75,
      "response_rate": 0.017
    },
    "budget_sweep": [...],
    "segment_breakdown": {...}
  }
}
```

### Frontend Components

#### HTML Template
- **File**: `templates/campaign_simulator.html`
- **Layout**: Two-column grid with control panel and main visualization area
- **Components**: Form controls, charts, tables, summary cards
- **Responsive**: Mobile-friendly design with collapsible panels

#### JavaScript Functionality
- **File**: `static/js/campaign_simulator.js`
- **Features**: Real-time API calls, Chart.js integration, form validation
- **Interactions**: Debounced filter updates, budget slider synchronization
- **Animations**: Smooth transitions and loading indicators

#### CSS Styling
- **File**: `static/css/style.css` (Campaign Simulator section)
- **Theme**: MIMI color scheme (Gold Commitment #D4AF37, Champagne #F7E7CE)
- **Design**: Modern card-based layout with gradients and shadows
- **Responsive**: Mobile-first design with grid layouts

## Installation and Setup

### Prerequisites
- Python 3.8+
- Flask application with existing MIMI structure
- Required Python packages: pandas, numpy, scikit-learn, joblib

### Setup Steps

1. **Generate Synthetic Data**
   ```bash
   python scripts/generate_campaign_data.py
   ```

2. **Train ML Model**
   ```bash
   python scripts/train_propensity_model.py
   ```

3. **Start Flask Application**
   ```bash
   python app.py
   ```

4. **Access Campaign Simulator**
   - Navigate to: `http://localhost:5000/campaign-simulator`
   - Login required (existing MIMI authentication)

## Usage Guide

### Getting Started
1. **Login** to the MIMI application
2. **Navigate** to Budget Analytics → Campaign Simulator
3. **Configure** campaign parameters in the left panel
4. **Run Simulation** to see predicted outcomes

### Campaign Configuration
1. **Select Channel**: Choose from digital_search, social, email, branch_promo, events
2. **Set Budget**: Use slider or input field (1,000 - 100,000 TND)
3. **Target Audience**: Optional filters for city, sector, age group, segment
4. **Run Simulation**: Click to generate predictions

### Interpreting Results
- **Expected Responses**: Predicted number of client responses
- **Expected Revenue**: Estimated revenue from campaign
- **Expected ROI**: Return on investment percentage
- **Response Rate**: Percentage of targeted clients expected to respond

### Budget Optimization
- Use the budget sweep chart to find optimal budget allocation
- Compare ROI across different budget levels
- Identify diminishing returns threshold

## Model Limitations

### Synthetic Data Constraints
- Data generated using statistical patterns, not real client behavior
- Response rates and patterns may not reflect actual market conditions
- Geographic and sector distributions are simplified

### Model Performance
- AUC Score of ~0.64 indicates moderate predictive power
- High class imbalance (0.84% response rate) affects precision
- Model trained on synthetic data with inherent limitations

### Recommendations
- Use for educational and demonstration purposes only
- Do not base actual campaign decisions on these predictions
- Consider as a prototype for real-world implementation

## Future Enhancements

### Data Integration
- Replace synthetic data with real campaign history
- Integrate with CRM and marketing automation systems
- Add real-time data feeds for dynamic updates

### Model Improvements
- Implement ensemble methods for better accuracy
- Add time-series forecasting for seasonal patterns
- Include external market factors and economic indicators

### Feature Additions
- A/B testing simulation capabilities
- Multi-channel campaign optimization
- Customer lifetime value integration
- Advanced segmentation algorithms

## Troubleshooting

### Common Issues

**Model Not Found Error**
- Ensure `scripts/train_propensity_model.py` has been run
- Check that `models/` directory contains required files

**Data Not Found Error**
- Run `scripts/generate_campaign_data.py` first
- Verify `data/synthetic_campaigns.csv` exists

**API Authentication Error**
- Ensure user is logged in to MIMI application
- Check session authentication status

**Chart Not Loading**
- Verify Chart.js CDN is accessible
- Check browser console for JavaScript errors
- Ensure `static/js/campaign_simulator.js` is loaded

### Performance Optimization
- Limit API query results for faster response times
- Use caching for frequently accessed propensity scores
- Implement pagination for large datasets

## Security Considerations

### API Security
- All endpoints require authentication (@login_required)
- Rate limiting implemented (when flask-limiter available)
- Input validation for all parameters

### Data Privacy
- Synthetic data contains no real client information
- All client IDs are randomly generated
- No sensitive financial data exposed

## Support and Maintenance

### Monitoring
- Check Flask application logs for errors
- Monitor API response times and success rates
- Track user engagement with simulator features

### Updates
- Retrain models periodically with new data
- Update synthetic data generation for new patterns
- Refresh visualizations and UI components

---

**Version**: 1.0  
**Last Updated**: 2024  
**Author**: MIMI Development Team  
**Contact**: For technical support, refer to MIMI application documentation
