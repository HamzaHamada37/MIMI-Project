from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, session
import pandas as pd
import json
import os
from werkzeug.utils import secure_filename
from functools import wraps

app = Flask(__name__)
app.secret_key = 'mimi-secret-key-2024'  # Change this in production
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variable to store the current dataset
current_data = None

# Simple user credentials (in production, use a proper database)
USERS = {
    'admin': 'admin123',
    'user': 'user123',
    'mimi': 'mimi2024'
}

def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session or not session['logged_in']:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page route"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        print(f"Login attempt - Username: '{username}', Password: '{password}'")
        print(f"Available users: {list(USERS.keys())}")

        if username and password and username in USERS and USERS[username] == password:
            session['logged_in'] = True
            session['username'] = username
            print(f"Login successful for user: {username}")
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('home'))
        else:
            print(f"Login failed - Username: '{username}', Password provided: {bool(password)}")
            flash('Invalid username or password. Please try again.', 'error')

    return render_template('login.html')

@app.route('/test-login')
def test_login():
    """Test login page route"""
    return render_template('test_login.html')

@app.route('/debug-session')
def debug_session():
    """Debug session information"""
    return {
        'session_data': dict(session),
        'logged_in': session.get('logged_in', False),
        'username': session.get('username', 'None'),
        'available_users': list(USERS.keys())
    }

@app.route('/logout')
def logout():
    """Logout route"""
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    """Home page route"""
    return render_template('home.html')

@app.route('/ml-marketing')
@login_required
def ml_marketing():
    """ML Marketing page route"""
    return render_template('ml_marketing.html')

@app.route('/dashboard')
@login_required
def dashboard():
    """Power BI Dashboard page route"""
    return render_template('dashboard.html')

@app.route('/client-analysis')
@login_required
def client_analysis():
    """Client Analysis page route"""
    return render_template('client_analysis.html')

@app.route('/about')
@login_required
def about():
    """About page route (optional)"""
    return render_template('about.html')

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'xlsx', 'xls', 'csv'}

def analyze_client_data(df):
    """Analyze client data and generate insights"""
    insights = {}

    try:
        # Basic statistics
        insights['total_records'] = len(df)
        insights['total_columns'] = len(df.columns)

        # Calculate unique customers (assuming first column contains customer IDs or similar)
        first_col = df.columns[0] if len(df.columns) > 0 else None
        if first_col:
            insights['unique_customers'] = df[first_col].nunique()
        else:
            insights['unique_customers'] = len(df)

        # Total transactions (same as total records)
        insights['total_transactions'] = len(df)

        # Identify key columns based on the data structure we saw
        ville_col = 'TUNIS'  # This seems to be the city column
        agence_col = 'SIEGE'  # This seems to be the agency column

        # Most recurring cities (VILLE)
        if ville_col in df.columns:
            ville_counts = df[ville_col].value_counts().head(10)
            insights['top_cities'] = ville_counts.to_dict()

        # Most working agencies (AGENCE)
        if agence_col in df.columns:
            agence_counts = df[agence_col].value_counts().head(10)
            insights['top_agencies'] = agence_counts.to_dict()

        # Client type analysis
        if 'PASSAGER' in df.columns:
            client_type_counts = df['PASSAGER'].value_counts().head(10)
            insights['client_types'] = client_type_counts.to_dict()

        # Activity analysis
        if 'MEDICAL' in df.columns:
            activity_counts = df['MEDICAL'].value_counts().head(10)
            insights['activities'] = activity_counts.to_dict()

        # Status analysis
        if 'CONTENTIEUX' in df.columns:
            status_counts = df['CONTENTIEUX'].value_counts().head(10)
            insights['status_distribution'] = status_counts.to_dict()

        return insights
    except Exception as e:
        print(f"Error analyzing data: {e}")
        return {}

def create_visualizations(df):
    """Create Chart.js compatible data from the dataset"""
    charts = {}

    # Define color schemes matching the theme
    primary_colors = [
        '#D4AF37',  # Gold Commitment
        '#F7E7CE',  # Champagne
        '#B8941F',  # Primary Dark
        '#E6D4B7',  # Secondary Dark
        '#FFD700',  # Gold
        '#FFA500',  # Orange
        '#FF8C00',  # Dark Orange
        '#DAA520',  # Goldenrod
        '#CD853F',  # Peru
        '#DEB887'   # Burlywood
    ]

    try:
        # 1. Top Cities Bar Chart
        if 'TUNIS' in df.columns:
            city_counts = df['TUNIS'].value_counts().head(10)
            charts['cities_chart'] = {
                'type': 'bar',
                'data': {
                    'labels': city_counts.index.tolist(),
                    'datasets': [{
                        'label': 'Number of Clients',
                        'data': city_counts.values.tolist(),
                        'backgroundColor': primary_colors[:len(city_counts)],
                        'borderColor': '#D4AF37',
                        'borderWidth': 2,
                        'borderRadius': 8,
                        'borderSkipped': False,
                    }]
                },
                'options': {
                    'responsive': True,
                    'maintainAspectRatio': False,
                    'plugins': {
                        'title': {
                            'display': True,
                            'text': 'Top 10 Cities by Client Count',
                            'font': {'size': 16, 'weight': 'bold'},
                            'color': '#2C2C2C'
                        },
                        'legend': {'display': False}
                    },
                    'scales': {
                        'y': {
                            'beginAtZero': True,
                            'grid': {'color': 'rgba(0,0,0,0.1)'},
                            'ticks': {'color': '#666666'}
                        },
                        'x': {
                            'grid': {'display': False},
                            'ticks': {'color': '#666666', 'maxRotation': 45}
                        }
                    },
                    'animation': {
                        'duration': 1500,
                        'easing': 'easeInOutQuart'
                    }
                }
            }

        # 2. Top Agencies Doughnut Chart
        if 'SIEGE' in df.columns:
            agency_counts = df['SIEGE'].value_counts().head(8)
            charts['agencies_chart'] = {
                'type': 'doughnut',
                'data': {
                    'labels': agency_counts.index.tolist(),
                    'datasets': [{
                        'data': agency_counts.values.tolist(),
                        'backgroundColor': primary_colors[:len(agency_counts)],
                        'borderColor': '#FFFFFF',
                        'borderWidth': 3,
                        'hoverBorderWidth': 5,
                        'hoverOffset': 10
                    }]
                },
                'options': {
                    'responsive': True,
                    'maintainAspectRatio': False,
                    'plugins': {
                        'title': {
                            'display': True,
                            'text': 'Top Agencies Distribution',
                            'font': {'size': 16, 'weight': 'bold'},
                            'color': '#2C2C2C'
                        },
                        'legend': {
                            'position': 'bottom',
                            'labels': {'color': '#666666', 'padding': 20}
                        }
                    },
                    'animation': {
                        'animateRotate': True,
                        'duration': 2000
                    }
                }
            }

        # 3. Client Types Horizontal Bar Chart
        if 'PASSAGER' in df.columns:
            client_type_counts = df['PASSAGER'].value_counts().head(8)
            charts['client_types_chart'] = {
                'type': 'bar',
                'data': {
                    'labels': client_type_counts.index.tolist(),
                    'datasets': [{
                        'label': 'Number of Clients',
                        'data': client_type_counts.values.tolist(),
                        'backgroundColor': primary_colors[:len(client_type_counts)],
                        'borderColor': '#D4AF37',
                        'borderWidth': 2,
                        'borderRadius': 8,
                    }]
                },
                'options': {
                    'indexAxis': 'y',
                    'responsive': True,
                    'maintainAspectRatio': False,
                    'plugins': {
                        'title': {
                            'display': True,
                            'text': 'Client Types Distribution',
                            'font': {'size': 16, 'weight': 'bold'},
                            'color': '#2C2C2C'
                        },
                        'legend': {'display': False}
                    },
                    'scales': {
                        'x': {
                            'beginAtZero': True,
                            'grid': {'color': 'rgba(0,0,0,0.1)'},
                            'ticks': {'color': '#666666'}
                        },
                        'y': {
                            'grid': {'display': False},
                            'ticks': {'color': '#666666'}
                        }
                    },
                    'animation': {
                        'duration': 1500,
                        'easing': 'easeInOutQuart'
                    }
                }
            }

        # 4. Activity Sectors Pie Chart
        if 'MEDICAL' in df.columns:
            activity_counts = df['MEDICAL'].value_counts().head(8)
            charts['activities_chart'] = {
                'type': 'pie',
                'data': {
                    'labels': activity_counts.index.tolist(),
                    'datasets': [{
                        'data': activity_counts.values.tolist(),
                        'backgroundColor': primary_colors[:len(activity_counts)],
                        'borderColor': '#FFFFFF',
                        'borderWidth': 3,
                        'hoverBorderWidth': 5,
                        'hoverOffset': 15
                    }]
                },
                'options': {
                    'responsive': True,
                    'maintainAspectRatio': False,
                    'plugins': {
                        'title': {
                            'display': True,
                            'text': 'Activity Sectors Distribution',
                            'font': {'size': 16, 'weight': 'bold'},
                            'color': '#2C2C2C'
                        },
                        'legend': {
                            'position': 'bottom',
                            'labels': {'color': '#666666', 'padding': 20}
                        }
                    },
                    'animation': {
                        'animateRotate': True,
                        'duration': 2000
                    }
                }
            }

        # 5. Status Distribution Bar Chart
        if 'CONTENTIEUX' in df.columns:
            status_counts = df['CONTENTIEUX'].value_counts().head(6)
            charts['status_chart'] = {
                'type': 'bar',
                'data': {
                    'labels': status_counts.index.tolist(),
                    'datasets': [{
                        'label': 'Number of Clients',
                        'data': status_counts.values.tolist(),
                        'backgroundColor': primary_colors[:len(status_counts)],
                        'borderColor': '#D4AF37',
                        'borderWidth': 2,
                        'borderRadius': 8,
                    }]
                },
                'options': {
                    'responsive': True,
                    'maintainAspectRatio': False,
                    'plugins': {
                        'title': {
                            'display': True,
                            'text': 'Client Status Distribution',
                            'font': {'size': 16, 'weight': 'bold'},
                            'color': '#2C2C2C'
                        },
                        'legend': {'display': False}
                    },
                    'scales': {
                        'y': {
                            'beginAtZero': True,
                            'grid': {'color': 'rgba(0,0,0,0.1)'},
                            'ticks': {'color': '#666666'}
                        },
                        'x': {
                            'grid': {'display': False},
                            'ticks': {'color': '#666666', 'maxRotation': 45}
                        }
                    },
                    'animation': {
                        'duration': 1500,
                        'easing': 'easeInOutQuart'
                    }
                }
            }

        # 6. Monthly Trend Analysis (if date column exists)
        date_columns = [col for col in df.columns if 'date' in col.lower() or '/' in str(df[col].iloc[0]) if len(df) > 0]
        if date_columns and len(date_columns) > 0:
            try:
                date_col = date_columns[0]
                # Convert to datetime and extract month
                df_temp = df.copy()
                df_temp[date_col] = pd.to_datetime(df_temp[date_col], errors='coerce')
                monthly_counts = df_temp[date_col].dt.to_period('M').value_counts().sort_index().head(12)

                charts['trend_chart'] = {
                    'type': 'line',
                    'data': {
                        'labels': [str(period) for period in monthly_counts.index],
                        'datasets': [{
                            'label': 'Monthly Transactions',
                            'data': monthly_counts.values.tolist(),
                            'borderColor': '#D4AF37',
                            'backgroundColor': 'rgba(212, 175, 55, 0.1)',
                            'borderWidth': 3,
                            'fill': True,
                            'tension': 0.4,
                            'pointBackgroundColor': '#D4AF37',
                            'pointBorderColor': '#FFFFFF',
                            'pointBorderWidth': 2,
                            'pointRadius': 6,
                            'pointHoverRadius': 8
                        }]
                    },
                    'options': {
                        'responsive': True,
                        'maintainAspectRatio': False,
                        'plugins': {
                            'title': {
                                'display': True,
                                'text': 'Monthly Transaction Trends',
                                'font': {'size': 16, 'weight': 'bold'},
                                'color': '#2C2C2C'
                            },
                            'legend': {'display': False}
                        },
                        'scales': {
                            'y': {
                                'beginAtZero': True,
                                'grid': {'color': 'rgba(0,0,0,0.1)'},
                                'ticks': {'color': '#666666'}
                            },
                            'x': {
                                'grid': {'display': False},
                                'ticks': {'color': '#666666', 'maxRotation': 45}
                            }
                        },
                        'animation': {
                            'duration': 2000,
                            'easing': 'easeInOutQuart'
                        }
                    }
                }
            except Exception as e:
                print(f"Error creating trend chart: {e}")

        return charts
    except Exception as e:
        print(f"Error creating visualizations: {e}")
        return {}

@app.route('/upload-excel', methods=['POST'])
@login_required
def upload_excel():
    """Handle Excel file upload and analysis"""
    global current_data

    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('client_analysis'))

    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('client_analysis'))

    if file and allowed_file(file.filename):
        try:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Read the Excel file
            if filename.endswith('.csv'):
                df = pd.read_csv(filepath)
            else:
                df = pd.read_excel(filepath)

            current_data = df

            # Analyze the data
            insights = analyze_client_data(df)
            charts = create_visualizations(df)

            # Clean up uploaded file
            os.remove(filepath)

            flash('File uploaded and analyzed successfully!', 'success')
            return render_template('client_analysis.html',
                                 insights=insights,
                                 charts=charts,
                                 data_uploaded=True,
                                 columns=df.columns.tolist(),
                                 shape=df.shape)

        except Exception as e:
            flash(f'Error processing file: {str(e)}', 'error')
            return redirect(url_for('client_analysis'))
    else:
        flash('Invalid file type. Please upload Excel (.xlsx, .xls) or CSV files only.', 'error')
        return redirect(url_for('client_analysis'))

@app.route('/analyze-default')
@login_required
def analyze_default():
    """Analyze the default CLIENT.xlsx file"""
    global current_data

    try:
        # Load the default CLIENT.xlsx file
        df = pd.read_excel('CLIENT.xlsx')
        current_data = df

        # Analyze the data
        insights = analyze_client_data(df)
        charts = create_visualizations(df)

        return render_template('client_analysis.html',
                             insights=insights,
                             charts=charts,
                             data_uploaded=True,
                             columns=df.columns.tolist(),
                             shape=df.shape,
                             default_analysis=True)

    except Exception as e:
        flash(f'Error analyzing default file: {str(e)}', 'error')
        return redirect(url_for('client_analysis'))

# ML API functionality
import joblib
import numpy as np

# Global variables for ML artifacts
_model_pipeline = None
_groups_data = None
_model_metadata = None

def load_ml_artifacts():
    """Load ML model artifacts and data"""
    global _model_pipeline, _groups_data, _model_metadata

    try:
        # Load model pipeline
        pipeline_path = os.path.join('..', 'models', 'full_pipeline.joblib')
        if os.path.exists(pipeline_path):
            _model_pipeline = joblib.load(pipeline_path)
            print("ML pipeline loaded successfully")

        # Load groups data
        groups_path = os.path.join('..', 'data', 'groups_agg_baseline.csv')
        if os.path.exists(groups_path):
            _groups_data = pd.read_csv(groups_path)
            print(f"Groups data loaded: {len(_groups_data)} groups")

        # Load model metadata
        metadata_path = os.path.join('..', 'models', 'model_metadata.json')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                _model_metadata = json.load(f)
            print("Model metadata loaded successfully")

        return True
    except Exception as e:
        print(f"Error loading ML artifacts: {e}")
        return False

def create_features_for_prediction(df):
    """Create features for prediction (same as training)"""
    df = df.copy()

    # Revenue per client
    df['revenue_per_client'] = df['total_revenue'] / df['client_count']

    # Budget efficiency (revenue per budget unit)
    df['budget_efficiency'] = df['total_revenue'] / (df['baseline_budget'] + 1)

    # Client density categories
    df['client_size_category'] = pd.cut(
        df['client_count'],
        bins=[0, 5, 20, 50, float('inf')],
        labels=['small', 'medium', 'large', 'enterprise']
    )

    # Revenue categories
    df['revenue_category'] = pd.cut(
        df['total_revenue'],
        bins=[0, 1000, 10000, 50000, float('inf')],
        labels=['low', 'medium', 'high', 'premium']
    )

    return df

@app.route('/api/ml/groups', methods=['GET'])
@login_required
def api_ml_groups():
    """Get all marketing groups with baseline data"""
    try:
        if _groups_data is None:
            return jsonify({'error': 'Groups data not loaded'}), 500

        # Convert to JSON-serializable format
        groups_json = _groups_data.to_dict('records')

        # Add summary statistics
        summary = {
            'total_groups': len(_groups_data),
            'total_clients': int(_groups_data['client_count'].sum()),
            'total_revenue': float(_groups_data['total_revenue'].sum()),
            'total_baseline_budget': float(_groups_data['baseline_budget'].sum()),
            'cities': sorted(_groups_data['city'].unique().tolist()),
            'agencies': sorted(_groups_data['agency'].unique().tolist()),
            'sectors': sorted(_groups_data['sector'].unique().tolist())
        }

        return jsonify({
            'groups': groups_json,
            'summary': summary,
            'timestamp': pd.Timestamp.now().isoformat()
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/simulate', methods=['POST'])
@login_required
def api_ml_simulate():
    """Simulate marketing budget adjustments and predict revenue"""
    try:
        if _model_pipeline is None or _groups_data is None:
            return jsonify({'error': 'ML artifacts not loaded'}), 500

        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400

        adjustments = data.get('adjustments', [])
        margin = data.get('margin', 0.20)  # Default 20% profit margin

        # Create a copy of groups data for simulation
        sim_data = _groups_data.copy()

        # Apply budget adjustments
        for adj in adjustments:
            city = adj.get('city')
            agency = adj.get('agency')
            sector = adj.get('sector')
            multiplier = adj.get('budget_multiplier', 1.0)

            # Find matching groups
            mask = (
                (sim_data['city'] == city) &
                (sim_data['agency'] == agency) &
                (sim_data['sector'] == sector)
            )

            if mask.any():
                # Update baseline budget
                sim_data.loc[mask, 'baseline_budget'] *= multiplier

        # Create features for prediction
        sim_data_features = create_features_for_prediction(sim_data)

        # Prepare features for model prediction
        categorical_features = ['city', 'agency', 'sector', 'client_size_category', 'revenue_category']
        numerical_features = ['client_count', 'baseline_budget', 'avg_revenue', 'std_revenue',
                            'total_amount_1', 'total_amount_2', 'revenue_per_client', 'budget_efficiency']

        all_features = categorical_features + numerical_features

        # Filter features that exist
        available_features = [f for f in all_features if f in sim_data_features.columns]
        X_sim = sim_data_features[available_features].copy()

        # Handle missing values and convert categorical columns to string
        for col in categorical_features:
            if col in X_sim.columns:
                X_sim[col] = X_sim[col].astype(str)
                X_sim[col] = X_sim[col].replace('nan', 'unknown')
                X_sim[col] = X_sim[col].fillna('unknown')

        for col in numerical_features:
            if col in X_sim.columns:
                X_sim[col] = X_sim[col].fillna(X_sim[col].median())

        # Make predictions
        predicted_revenue = _model_pipeline.predict(X_sim)

        # Calculate results for each group
        results = []
        for i, row in sim_data.iterrows():
            pred_revenue = float(predicted_revenue[i])
            new_budget = float(row['baseline_budget'])
            pred_profit = pred_revenue * margin - new_budget

            # Calculate delta from original
            original_revenue = float(row['total_revenue'])
            original_budget = float(_groups_data.loc[i, 'baseline_budget'])
            original_profit = original_revenue * margin - original_budget
            delta_profit = pred_profit - original_profit

            result = {
                'city': row['city'],
                'agency': row['agency'],
                'sector': row['sector'],
                'client_count': int(row['client_count']),
                'total_revenue': original_revenue,
                'baseline_budget': original_budget,
                'new_budget': new_budget,
                'pred_revenue': pred_revenue,
                'pred_profit': pred_profit,
                'delta_profit': delta_profit
            }
            results.append(result)

        # Calculate summary
        summary = {
            'total_new_budget': sum(r['new_budget'] for r in results),
            'total_pred_revenue': sum(r['pred_revenue'] for r in results),
            'total_pred_profit': sum(r['pred_profit'] for r in results),
            'total_delta_profit': sum(r['delta_profit'] for r in results),
            'margin_used': margin,
            'adjustments_applied': len(adjustments)
        }

        return jsonify({
            'groups': results,
            'summary': summary,
            'timestamp': pd.Timestamp.now().isoformat()
        })

    except Exception as e:
        print(f"Simulation error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/optimize', methods=['POST'])
@login_required
def api_ml_optimize():
    """Optimize budget allocation using ROI-based greedy algorithm"""
    try:
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400

        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400

        # Check if ML artifacts are loaded
        if _model_pipeline is None or _groups_data is None:
            return jsonify({'error': 'ML artifacts not loaded'}), 500

        # Extract parameters
        total_budget = data.get('total_budget', _groups_data['baseline_budget'].sum())
        margin = data.get('margin', 0.2)
        max_multiplier = data.get('max_multiplier', 3.0)
        min_multiplier = data.get('min_multiplier', 0.5)

        # Optimize budget allocation
        optimized_groups, optimization_summary = optimize_budget_allocation(
            _groups_data.copy(),
            total_budget,
            margin,
            max_multiplier,
            min_multiplier
        )

        # Prepare response
        response_data = {
            'groups': optimized_groups.to_dict('records'),
            'summary': optimization_summary,
            'timestamp': pd.Timestamp.now().isoformat()
        }

        return jsonify(response_data)

    except Exception as e:
        print(f"Optimization error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

def optimize_budget_allocation(groups_df, total_budget, margin=0.2, max_multiplier=3.0, min_multiplier=0.5):
    """
    Optimize budget allocation using greedy ROI-based algorithm
    """
    # Initialize with baseline budgets
    groups_df = groups_df.copy()
    groups_df['current_budget'] = groups_df['baseline_budget'].copy()
    groups_df['budget_multiplier'] = 1.0

    # Calculate initial predictions
    groups_df_features = create_features_for_prediction(groups_df)
    groups_df['pred_revenue'] = _model_pipeline.predict(groups_df_features)
    groups_df['pred_profit'] = groups_df['pred_revenue'] * margin - groups_df['current_budget']

    # Available budget for optimization
    current_total = groups_df['current_budget'].sum()
    remaining_budget = total_budget - current_total

    # Greedy optimization loop
    iterations = 0
    max_iterations = 50  # Reduced for performance

    while remaining_budget > 100 and iterations < max_iterations:
        best_roi = -float('inf')
        best_group_idx = None

        # Evaluate ROI for each group if we increase their budget
        for idx, row in groups_df.iterrows():
            current_multiplier = row['budget_multiplier']

            # Skip if already at maximum multiplier
            if current_multiplier >= max_multiplier:
                continue

            # Calculate new multiplier (small increment)
            new_multiplier = min(current_multiplier + 0.1, max_multiplier)
            new_budget = row['baseline_budget'] * new_multiplier
            budget_increase = new_budget - row['current_budget']

            # Skip if budget increase exceeds remaining budget
            if budget_increase > remaining_budget:
                continue

            # Estimate ROI (simplified calculation for performance)
            revenue_increase = budget_increase * 2.5  # Rough estimate
            profit_increase = revenue_increase * margin - budget_increase
            roi = profit_increase / budget_increase if budget_increase > 0 else 0

            # Track best ROI
            if roi > best_roi:
                best_roi = roi
                best_group_idx = idx

        # Apply best change if profitable
        if best_group_idx is not None and best_roi > 0:
            old_budget = groups_df.loc[best_group_idx, 'current_budget']
            new_multiplier = min(groups_df.loc[best_group_idx, 'budget_multiplier'] + 0.1, max_multiplier)
            new_budget = groups_df.loc[best_group_idx, 'baseline_budget'] * new_multiplier

            # Update the group
            groups_df.loc[best_group_idx, 'current_budget'] = new_budget
            groups_df.loc[best_group_idx, 'budget_multiplier'] = new_multiplier

            # Update remaining budget
            remaining_budget -= (new_budget - old_budget)
        else:
            # No profitable changes found, exit
            break

        iterations += 1

    # Final predictions with optimized budgets
    groups_df['baseline_budget'] = groups_df['current_budget']  # Update for final prediction
    groups_df_features = create_features_for_prediction(groups_df)
    groups_df['pred_revenue'] = _model_pipeline.predict(groups_df_features)
    groups_df['pred_profit'] = groups_df['pred_revenue'] * margin - groups_df['current_budget']

    # Calculate summary
    total_new_budget = groups_df['current_budget'].sum()
    total_pred_revenue = groups_df['pred_revenue'].sum()
    total_pred_profit = groups_df['pred_profit'].sum()

    summary = {
        'total_budget_allocated': total_new_budget,
        'total_pred_revenue': total_pred_revenue,
        'total_pred_profit': total_pred_profit,
        'budget_utilization': total_new_budget / total_budget,
        'optimization_iterations': iterations,
        'groups_optimized': len(groups_df[groups_df['budget_multiplier'] != 1.0]),
        'margin_used': margin
    }

    return groups_df, summary

# Initialize ML artifacts
load_ml_artifacts()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
