# 🛠️ Troubleshooting & FAQ Guide

## Frequently Asked Questions

This comprehensive guide addresses common issues, questions, and solutions for the Budget Elasticity Analysis feature.

---

## 🚨 Common Issues & Solutions

### 1. Prediction Errors

#### ❌ **Issue**: "Invalid input parameters" error
**Symptoms**: API returns 400 error with validation message

**Solutions**:
```python
# ✅ Correct format
{
    "city": "Casablanca",           # String, valid city name
    "sector": "Technology",         # String, valid sector
    "bank": "BMCE",                # String, valid bank
    "campaign_type": "Email",       # String, valid campaign type
    "budget_allocated": 10000.0,    # Float, 1000-1000000 range
    "client_count": 1000           # Integer, 100-100000 range
}

# ❌ Common mistakes to avoid
{
    "city": "casablanca",          # Wrong case
    "sector": "Tech",              # Abbreviated name
    "bank": "",                    # Empty string
    "campaign_type": "email",      # Wrong case
    "budget_allocated": "10000",   # String instead of number
    "client_count": 50             # Below minimum range
}
```

**Valid Values**:
- **Cities**: Casablanca, Rabat, Marrakech, Fes, Tangier, Agadir, Meknes
- **Sectors**: Technology, Finance, Healthcare, Retail, Manufacturing
- **Banks**: BMCE, BMCI, CIH, Attijariwafa
- **Campaign Types**: Email, SMS, Phone, Direct Mail

#### ❌ **Issue**: "Model unavailable" error
**Symptoms**: 503 error, prediction service down

**Solutions**:
1. **Check System Status**:
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Restart Application**:
   ```bash
   # Stop current process
   pkill -f "python app.py"
   
   # Restart application
   cd "PFE MIMI"
   python app.py
   ```

3. **Verify Model Files**:
   ```bash
   ls -la models/
   # Should show: response_model.joblib, revenue_model.joblib, roi_model.joblib
   ```

#### ❌ **Issue**: Predictions seem unrealistic
**Symptoms**: ROI > 500% or response rate > 10%

**Solutions**:
1. **Check Input Ranges**:
   ```python
   # Verify inputs are within realistic ranges
   if budget_allocated > 100000:
       print("Budget may be too high for accurate prediction")
   
   if client_count < 500:
       print("Client count may be too low for reliable prediction")
   ```

2. **Review Confidence Score**:
   ```python
   if confidence_score < 70:
       print("Low confidence - prediction may be unreliable")
       print("Consider adjusting parameters or seeking additional data")
   ```

3. **Use Scenario Comparison**:
   ```python
   # Compare with similar scenarios
   similar_scenarios = get_similar_scenarios(current_params)
   for scenario in similar_scenarios:
       print(f"Similar case: ROI = {scenario['roi']}%")
   ```

### 2. Performance Issues

#### ❌ **Issue**: Slow prediction response (>5 seconds)
**Symptoms**: Long wait times, timeout errors

**Solutions**:
1. **Enable Caching**:
   ```python
   # Check if Redis is running
   redis-cli ping
   # Should return: PONG
   
   # If not installed:
   # Windows: Download from https://redis.io/download
   # Linux: sudo apt-get install redis-server
   # macOS: brew install redis
   ```

2. **Optimize Database**:
   ```bash
   # Run database optimization
   python -c "
   from database.database_optimizer import DatabaseOptimizer
   optimizer = DatabaseOptimizer()
   optimizer.optimize_all_tables()
   print('Database optimization complete')
   "
   ```

3. **Check System Resources**:
   ```bash
   # Monitor system usage
   python -c "
   import psutil
   print(f'CPU: {psutil.cpu_percent()}%')
   print(f'Memory: {psutil.virtual_memory().percent}%')
   print(f'Disk: {psutil.disk_usage(\"/\").percent}%')
   "
   ```

#### ❌ **Issue**: Memory usage too high
**Symptoms**: System slowdown, out of memory errors

**Solutions**:
1. **Clear Model Cache**:
   ```python
   # Clear cached models
   from performance.optimization import PerformanceOptimizer
   optimizer = PerformanceOptimizer()
   optimizer.clear_model_cache()
   ```

2. **Reduce Concurrent Requests**:
   ```python
   # Limit concurrent predictions
   MAX_CONCURRENT_PREDICTIONS = 5  # Reduce from default 10
   ```

3. **Restart Application Periodically**:
   ```bash
   # Set up automatic restart (Linux/macOS)
   crontab -e
   # Add: 0 2 * * * /path/to/restart_script.sh
   ```

### 3. Database Issues

#### ❌ **Issue**: "Database locked" error
**Symptoms**: SQLite database lock errors

**Solutions**:
1. **Check for Long-Running Queries**:
   ```python
   # Kill long-running processes
   import sqlite3
   conn = sqlite3.connect('budget_elasticity.db')
   conn.execute('PRAGMA busy_timeout = 30000')  # 30 second timeout
   conn.close()
   ```

2. **Enable WAL Mode**:
   ```python
   # Enable Write-Ahead Logging for better concurrency
   import sqlite3
   conn = sqlite3.connect('budget_elasticity.db')
   conn.execute('PRAGMA journal_mode = WAL')
   conn.close()
   ```

3. **Database Maintenance**:
   ```bash
   # Run database maintenance
   python -c "
   from database.budget_elasticity_db import BudgetElasticityDB
   db = BudgetElasticityDB()
   db.vacuum_database()
   print('Database maintenance complete')
   "
   ```

### 4. Frontend Issues

#### ❌ **Issue**: Charts not displaying
**Symptoms**: Empty chart containers, JavaScript errors

**Solutions**:
1. **Check JavaScript Console**:
   ```javascript
   // Open browser console (F12) and look for errors
   // Common issues:
   // - Chart.js not loaded
   // - Invalid data format
   // - Missing DOM elements
   ```

2. **Verify Chart.js Loading**:
   ```html
   <!-- Ensure Chart.js is loaded -->
   <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
   
   <!-- Check if Chart is available -->
   <script>
   if (typeof Chart === 'undefined') {
       console.error('Chart.js not loaded');
   }
   </script>
   ```

3. **Clear Browser Cache**:
   ```bash
   # Hard refresh: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)
   # Or clear browser cache manually
   ```

#### ❌ **Issue**: Budget slider not working
**Symptoms**: Slider doesn't move or update values

**Solutions**:
1. **Check jQuery Loading**:
   ```javascript
   // Verify jQuery is loaded
   if (typeof $ === 'undefined') {
       console.error('jQuery not loaded');
   }
   ```

2. **Reinitialize Slider**:
   ```javascript
   // Reinitialize budget slider
   $('#budget-slider').slider('destroy').slider({
       min: 1000,
       max: 100000,
       step: 1000,
       value: 10000
   });
   ```

3. **Check CSS Conflicts**:
   ```css
   /* Ensure slider styles are not overridden */
   .ui-slider {
       position: relative !important;
       text-align: left !important;
   }
   ```

---

## ❓ Frequently Asked Questions

### General Questions

#### Q: How accurate are the predictions?
**A**: The models achieve 87-91% accuracy (R² scores) on historical data. However, accuracy depends on:
- **Input Quality**: Accurate, realistic parameters
- **Market Conditions**: Stable economic environment
- **Historical Similarity**: How similar your scenario is to training data
- **Confidence Score**: Higher confidence = more reliable predictions

#### Q: How often are the models updated?
**A**: 
- **Performance Monitoring**: Daily automated checks
- **Model Retraining**: Quarterly with new data
- **Major Updates**: Annually or when significant market changes occur
- **Bug Fixes**: As needed for critical issues

#### Q: Can I use this for non-marketing campaigns?
**A**: The models are specifically trained for marketing campaigns. For other use cases:
- **Sales Campaigns**: May work with reduced accuracy
- **Product Launches**: Limited applicability
- **General Business**: Not recommended
- **Custom Models**: Contact support for specialized models

#### Q: What's the difference between response rate and ROI?
**A**:
- **Response Rate**: Percentage of people who respond (3.2% = 32 out of 1000)
- **ROI**: Return on investment percentage (85% = earn 1.85 MAD per 1 MAD spent)
- **Revenue**: Total money earned from campaign (18,500 MAD)
- **Confidence**: How reliable the prediction is (92% = very reliable)

### Technical Questions

#### Q: Why do I get different results for the same inputs?
**A**: This can happen due to:
1. **Model Updates**: Models may have been retrained
2. **Caching Issues**: Clear cache and try again
3. **Rounding Differences**: Minor variations in floating-point calculations
4. **Session Data**: Different user sessions may have different contexts

**Solution**:
```python
# For consistent results, use the same session and clear cache
import requests
session = requests.Session()
response = session.post('/api/predict-elasticity', json=params)
```

#### Q: How do I interpret confidence scores?
**A**: Confidence scores indicate prediction reliability:

| Score | Meaning | Action |
|-------|---------|--------|
| 90-100% | Very Reliable | Proceed with confidence |
| 80-89% | Reliable | Good for decision making |
| 70-79% | Moderately Reliable | Consider additional validation |
| 60-69% | Less Reliable | Use with caution |
| <60% | Unreliable | Seek more data or expert opinion |

#### Q: What causes low confidence scores?
**A**: Low confidence can result from:
1. **Unusual Parameter Combinations**: Outside typical ranges
2. **Limited Training Data**: New market segments or scenarios
3. **Extreme Values**: Very high/low budgets or client counts
4. **Model Uncertainty**: High variance in ensemble predictions

#### Q: Can I export predictions for reporting?
**A**: Yes, multiple export options are available:
```python
# Export formats supported
export_formats = {
    'PDF': 'Professional reports with charts',
    'Excel': 'Detailed data for analysis', 
    'PowerPoint': 'Presentation-ready slides',
    'CSV': 'Raw data for custom analysis',
    'JSON': 'API-compatible format'
}
```

### Business Questions

#### Q: What budget range gives the best ROI?
**A**: This varies by sector and campaign type, but general patterns:
- **Technology Sector**: 15,000-25,000 MAD optimal range
- **Finance Sector**: 20,000-35,000 MAD optimal range
- **Healthcare Sector**: 10,000-20,000 MAD optimal range
- **Retail Sector**: 8,000-18,000 MAD optimal range

Use the budget optimizer to find your specific optimal range.

#### Q: How do I compare different campaign strategies?
**A**: Use the scenario comparison feature:
1. **Create Multiple Scenarios**: Different cities, sectors, budgets
2. **Save Each Scenario**: Give descriptive names
3. **Compare Side-by-Side**: Use the comparison tool
4. **Analyze Results**: Look for patterns and best performers

#### Q: Should I trust predictions with low confidence?
**A**: Low confidence predictions should be used carefully:
- **Supplement with Expert Opinion**: Consult domain experts
- **Use Conservative Estimates**: Apply safety margins
- **Gather More Data**: Collect additional market research
- **Test Small Scale**: Run pilot campaigns first

#### Q: How do external factors affect predictions?
**A**: The models don't account for:
- **Economic Conditions**: Recession, inflation, market volatility
- **Seasonal Events**: Holidays, special occasions
- **Competitive Activity**: Competitor campaigns
- **Regulatory Changes**: New laws or restrictions
- **Technology Changes**: New platforms or methods

Consider these factors when interpreting predictions.

---

## 🔧 Troubleshooting Checklist

### Before Contacting Support

#### ✅ **System Check**
- [ ] Application is running (check http://localhost:5000)
- [ ] Database files exist in correct location
- [ ] Model files are present in models/ directory
- [ ] No error messages in console/logs
- [ ] Browser cache cleared (Ctrl+F5)

#### ✅ **Input Validation**
- [ ] All required fields filled
- [ ] Values within valid ranges
- [ ] Correct spelling and capitalization
- [ ] No special characters in text fields
- [ ] Numbers in correct format (not strings)

#### ✅ **Performance Check**
- [ ] System resources not maxed out
- [ ] No other heavy applications running
- [ ] Network connection stable
- [ ] Sufficient disk space available
- [ ] Recent system restart if issues persist

### Diagnostic Commands

#### System Health Check
```bash
# Check application status
curl -s http://localhost:5000/api/health | python -m json.tool

# Check system resources
python -c "
import psutil
print(f'CPU: {psutil.cpu_percent()}%')
print(f'Memory: {psutil.virtual_memory().percent}%')
print(f'Disk: {psutil.disk_usage(\".\").percent}%')
"

# Check database
python -c "
import sqlite3
try:
    conn = sqlite3.connect('budget_elasticity.db')
    cursor = conn.execute('SELECT COUNT(*) FROM budget_scenarios')
    print(f'Database OK: {cursor.fetchone()[0]} scenarios')
    conn.close()
except Exception as e:
    print(f'Database Error: {e}')
"
```

#### Model Validation
```bash
# Check model files
python -c "
import os
import joblib

model_files = [
    'models/response_model.joblib',
    'models/revenue_model.joblib', 
    'models/roi_model.joblib'
]

for file in model_files:
    if os.path.exists(file):
        try:
            model = joblib.load(file)
            print(f'✅ {file}: OK')
        except Exception as e:
            print(f'❌ {file}: Error - {e}')
    else:
        print(f'❌ {file}: Missing')
"
```

---

## 📞 Getting Help

### Self-Service Resources
1. **Documentation**: Check all documentation files first
2. **API Reference**: Test endpoints with provided examples
3. **Model Guide**: Understand prediction limitations
4. **User Guide**: Follow step-by-step tutorials

### Contact Support

#### 📧 **Email Support**
- **Address**: support@mimi-platform.com
- **Response Time**: 24-48 hours
- **Include**: Error messages, screenshots, system info

#### 💬 **Live Chat**
- **Hours**: 9 AM - 6 PM (GMT+1)
- **Languages**: English, French, Arabic
- **Best For**: Quick questions and troubleshooting

#### 📞 **Phone Support**
- **Number**: +212 5XX-XXX-XXX
- **Hours**: 9 AM - 5 PM (GMT+1)
- **Best For**: Urgent issues and complex problems

#### 🐛 **Bug Reports**
When reporting bugs, include:
1. **Steps to Reproduce**: Exact sequence of actions
2. **Expected Behavior**: What should happen
3. **Actual Behavior**: What actually happens
4. **System Information**: OS, browser, Python version
5. **Error Messages**: Complete error text
6. **Screenshots**: Visual evidence of the issue

### Community Resources
- **Knowledge Base**: help.mimi-platform.com
- **User Forum**: community.mimi-platform.com
- **Video Tutorials**: youtube.com/mimi-platform
- **GitHub Issues**: github.com/mimi-platform/budget-elasticity

---

**Still having issues? Don't hesitate to reach out - we're here to help! 🚀**
