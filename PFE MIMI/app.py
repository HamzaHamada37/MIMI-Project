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

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
