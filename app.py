import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
import sqlite3
import hashlib

# ==========================================
# PAGE CONFIGURATION (MUST BE FIRST)
# ==========================================
st.set_page_config(
    page_title="UAV Avionics Health Monitor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS - AVIATION THEME
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    :root {
        --primary-bg: #0a1628;
        --secondary-bg: #1a2a4a;
        --accent-color: #00d4ff;
        --warning-color: #ff6b35;
        --danger-color: #ff1744;
        --success-color: #00e676;
        --text-color: #e0e8f0;
    }
    
    body {
        font-family: 'Inter', sans-serif;
        background-color: var(--primary-bg);
        color: var(--text-color);
    }
    
    /* Login Container */
    .login-container {
        max-width: 500px;
        margin: 3rem auto;
        padding: 3rem;
        background: linear-gradient(135deg, rgba(26, 42, 74, 0.95) 0%, rgba(10, 22, 40, 0.95) 100%);
        border-radius: 20px;
        box-shadow: 0 0 40px rgba(0, 212, 255, 0.2), 0 10px 30px rgba(0, 0, 0, 0.5);
        border: 1px solid rgba(0, 212, 255, 0.3);
        backdrop-filter: blur(10px);
    }
    
    .login-title {
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .login-title h1 {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00d4ff, #0099cc);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .login-tagline {
        text-align: center;
        color: #8899aa;
        font-size: 0.95rem;
        margin-bottom: 2rem;
        letter-spacing: 0.5px;
    }
    
    /* Button Styles */
    .stButton button {
        background: linear-gradient(135deg, #00d4ff, #0099cc);
        color: #0a1628;
        width: 100%;
        border: none;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        border-radius: 8px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 212, 255, 0.3);
    }
    
    .stButton button:hover {
        background: linear-gradient(135deg, #00e6ff, #00aadd);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 212, 255, 0.4);
    }
    
    .stButton button:active {
        transform: translateY(0);
    }
    
    /* Danger Button */
    .stButton button[kind="secondary"] {
        background: linear-gradient(135deg, #ff1744, #cc0033);
        color: white;
    }
    
    .stButton button[kind="secondary"]:hover {
        background: linear-gradient(135deg, #ff3366, #dd0044);
    }
    
    /* Input Styles */
    .stTextInput input, .stSelectbox select {
        background-color: rgba(26, 42, 74, 0.8);
        border: 1px solid rgba(0, 212, 255, 0.3);
        border-radius: 8px;
        color: var(--text-color);
        padding: 0.75rem;
    }
    
    .stTextInput input:focus, .stSelectbox select:focus {
        border-color: var(--accent-color);
        box-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
        outline: none;
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(26, 42, 74, 0.8) 0%, rgba(10, 22, 40, 0.8) 100%);
        border: 1px solid rgba(0, 212, 255, 0.2);
        border-radius: 12px;
        padding: 1.5rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        border-color: rgba(0, 212, 255, 0.5);
        box-shadow: 0 6px 20px rgba(0, 212, 255, 0.2);
    }
    
    /* Status Indicators */
    .status-critical {
        border-left: 4px solid var(--danger-color);
    }
    
    .status-healthy {
        border-left: 4px solid var(--success-color);
    }
    
    /* Sidebar Styles */
    .sidebar-user-info {
        background: linear-gradient(135deg, rgba(26, 42, 74, 0.9) 0%, rgba(10, 22, 40, 0.9) 100%);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(0, 212, 255, 0.2);
    }
    
    .user-avatar {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: linear-gradient(135deg, #00d4ff, #0099cc);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.2rem;
        color: #0a1628;
        margin-bottom: 0.75rem;
    }
    
    .role-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .role-admin {
        background: linear-gradient(135deg, #ffd700, #ffaa00);
        color: #0a1628;
    }
    
    .role-engineer {
        background: linear-gradient(135deg, #00d4ff, #0099cc);
        color: #0a1628;
    }
    
    .role-operator {
        background: linear-gradient(135deg, #00e676, #00cc66);
        color: #0a1628;
    }
    
    /* Footer Styles */
    .footer {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, rgba(10, 22, 40, 0.95) 0%, rgba(26, 42, 74, 0.95) 100%);
        border-top: 1px solid rgba(0, 212, 255, 0.2);
        color: #8899aa;
        font-size: 0.85rem;
        margin-top: 2rem;
    }
    
    /* Expander Styles */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, rgba(26, 42, 74, 0.8) 0%, rgba(10, 22, 40, 0.8) 100%);
        border: 1px solid rgba(0, 212, 255, 0.2);
        border-radius: 8px;
    }
    
    /* Tab Styles */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(26, 42, 74, 0.5);
        border-radius: 8px 8px 0 0;
        padding: 0.75rem 1.5rem;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.2) 0%, rgba(0, 153, 204, 0.2) 100%);
        border-bottom: 2px solid var(--accent-color);
    }
    
    /* Divider Styles */
    hr {
        border-color: rgba(0, 212, 255, 0.2);
    }
    
    /* Download Button */
    .stDownloadButton button {
        background: linear-gradient(135deg, #00d4ff, #0099cc);
        color: #0a1628;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# DATABASE INITIALIZATION
# ==========================================
# Initializes SQLite database with three tables:
# - users: Stores user accounts with authentication and role information
# - telemetry: Stores flight telemetry data for historical analysis
# - alerts: Stores anomaly alerts for tracking and acknowledgment
# Also creates default users for initial system access

def init_db():
    """Initialize database tables and create default users."""
    conn = sqlite3.connect('uav_platform.db')
    c = conn.cursor()

    # Users table for authentication and role-based access
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Telemetry table for storing flight data
    c.execute('''
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_id INTEGER NOT NULL,
            time_seconds INTEGER NOT NULL,
            current_a REAL NOT NULL,
            temperature_c REAL NOT NULL,
            is_anomaly INTEGER DEFAULT 0,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Alerts table for tracking anomaly notifications
    c.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_id INTEGER NOT NULL,
            alert_time_seconds INTEGER NOT NULL,
            user_id INTEGER,
            is_acknowledged INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create default users with hashed passwords
    admin_pw = hashlib.sha256("admin123".encode()).hexdigest()
    engineer_pw = hashlib.sha256("engineer123".encode()).hexdigest()
    operator_pw = hashlib.sha256("operator123".encode()).hexdigest()

    default_users = [
        ("admin@avionav.com", admin_pw, "admin"),
        ("engineer@avionav.com", engineer_pw, "maintenance_engineer"),
        ("operator@avionav.com", operator_pw, "drone_operator")
    ]

    # Insert default users (skip if already exists)
    for email, pw, role in default_users:
        try:
            c.execute("INSERT INTO users (email, password_hash, role, is_active) VALUES (?, ?, ?, 1)",
                      (email, pw, role))
        except sqlite3.IntegrityError:
            pass

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

init_db()

# ==========================================
# AUTHENTICATION FUNCTIONS
# ==========================================
# Functions for user authentication, user management, and profile updates.
# All passwords are hashed using SHA-256 before storage.

def check_login(email, password):
    """
    Check user credentials and return user data if valid.
    Returns: tuple (id, email, role) if valid, None otherwise.
    """
    if not email or not password:
        return None
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("SELECT id, email, role FROM users WHERE email = ? AND password_hash = ? AND is_active = 1",
                      (email, password_hash))
            user = c.fetchone()
            return user
    except sqlite3.Error as e:
        print(f"Database error during login: {e}")
        return None

def get_all_users():
    """Retrieve all users from database"""
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("SELECT id, email, role, is_active, created_at FROM users")
            users = c.fetchall()
            return users
    except sqlite3.Error as e:
        print(f"Database error retrieving users: {e}")
        return []

def get_user_by_id(user_id):
    """Retrieve user by ID"""
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("SELECT id, email, role, is_active FROM users WHERE id = ?", (user_id,))
            user = c.fetchone()
            return user
    except sqlite3.Error as e:
        print(f"Database error retrieving user: {e}")
        return None

def create_user(email, password, role):
    """Create a new user"""
    if not email or not password or not role:
        return False
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("INSERT INTO users (email, password_hash, role, is_active) VALUES (?, ?, ?, 1)",
                      (email, password_hash, role))
            conn.commit()
            return True
    except sqlite3.IntegrityError:
        return False
    except sqlite3.Error as e:
        print(f"Database error creating user: {e}")
        return False

def disable_user(user_id):
    """Disable a user account"""
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET is_active = 0 WHERE id = ?", (user_id,))
            conn.commit()
    except sqlite3.Error as e:
        print(f"Database error disabling user: {e}")

def enable_user(user_id):
    """Enable a user account"""
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET is_active = 1 WHERE id = ?", (user_id,))
            conn.commit()
    except sqlite3.Error as e:
        print(f"Database error enabling user: {e}")

def delete_user(user_id):
    """Delete a user account"""
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
    except sqlite3.Error as e:
        print(f"Database error deleting user: {e}")

def update_user(user_id, email, role, is_active):
    """Update user information"""
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET email = ?, role = ?, is_active = ? WHERE id = ?",
                      (email, role, is_active, user_id))
            conn.commit()
    except sqlite3.Error as e:
        print(f"Database error updating user: {e}")

def update_own_password(user_id, new_password):
    """Update user's own password"""
    if not new_password:
        return False
    
    password_hash = hashlib.sha256(new_password.encode()).hexdigest()
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))
            conn.commit()
            return True
    except sqlite3.Error as e:
        print(f"Database error updating password: {e}")
        return False

def update_own_email(user_id, new_email):
    """Update user's own email"""
    if not new_email:
        return False
    
    try:
        with sqlite3.connect('uav_platform.db') as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET email = ? WHERE id = ?", (new_email, user_id))
            conn.commit()
            return True
    except sqlite3.IntegrityError:
        return False
    except sqlite3.Error as e:
        print(f"Database error updating email: {e}")
        return False

# ==========================================
# SESSION MANAGEMENT
# ==========================================
# Initialize Streamlit session state variables for tracking user login status,
# user information, and UI state across page reruns.

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_email' not in st.session_state:
    st.session_state.user_email = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'show_profile' not in st.session_state:
    st.session_state.show_profile = False
if 'delete_confirmation' not in st.session_state:
    st.session_state.delete_confirmation = None

# ==========================================
# LOAD DATA AND MODEL
# ==========================================
# Loads the trained Isolation Forest model and telemetry CSV data.
# Uses @st.cache_resource to cache these expensive operations across reruns.
# Automatically detects CSV separator (comma or semicolon) and validates columns.

@st.cache_resource
def load_assets():
    """
    Load the trained ML model and telemetry data.
    Returns: (model, dataframe) tuple.
    Raises: FileNotFoundError if CSV missing, KeyError for invalid columns.
    """
    try:
        # Load the pre-trained Isolation Forest model
        model = joblib.load('isolation_forest_model.joblib')
        
        # Detect separator and load CSV (handles both comma and semicolon)
        with open('uav_motor_telemetry.csv', 'r', encoding='utf-8') as f:
            first_line = f.readline().strip()
        
        sep = ';' if ';' in first_line else ','
        data = pd.read_csv('uav_motor_telemetry.csv', sep=sep)
        
        # Strip whitespace from column names for consistency
        data.columns = data.columns.str.strip()
        
        # Validate required columns exist
        required_columns = ['Flight_ID', 'Time_Seconds', 'Current_A', 'Temperature_C']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            raise KeyError(f"Missing required columns: {missing_columns}. Available columns: {list(data.columns)}")
        
        print(f"CSV loaded successfully. Columns: {list(data.columns)}")
        return model, data
        
    except FileNotFoundError:
        raise FileNotFoundError("CSV file 'uav_motor_telemetry.csv' not found in the current directory.")
    except Exception as e:
        raise Exception(f"Error loading assets: {e}")

try:
    model, data = load_assets()
except Exception as e:
    st.error(f"❌ Error loading data: {e}")
    st.stop()

FLIGHT_COL = 'Flight_ID'
TIME_COL = 'Time_Seconds'
CURRENT_COL = 'Current_A'
TEMP_COL = 'Temperature_C'

features = [CURRENT_COL, TEMP_COL]

# ==========================================
# PREDICTION FUNCTIONS (RUL - Remaining Useful Life)
# ==========================================
# Functions for predictive maintenance using linear regression to estimate
# when the motor will reach failure threshold (70°C).

def predict_rul(df_flight):
    """
    Predict Remaining Useful Life (RUL) using linear regression.
    Uses last 200 data points to fit a trend and predict when temperature
    will reach the 70°C failure threshold.
    
    Args:
        df_flight: DataFrame containing flight telemetry data
        
    Returns:
        tuple: (forecast_df, rul_seconds) or (None, None) if no trend detected
    """
    try:
        from sklearn.linear_model import LinearRegression
        
        # Use last 200 data points
        recent = df_flight.tail(200)
        x = recent[['Time_Seconds']].values
        y = recent[TEMP_COL].values
        
        # Fit linear regression
        model_lr = LinearRegression().fit(x, y)
        slope = model_lr.coef_[0]
        
        # If not increasing, no failure predicted
        if slope <= 0:
            return None, None
        
        # Threshold for motor failure
        threshold = 70.0
        current_time = df_flight['Time_Seconds'].iloc[-1]
        current_value = y[-1]
        
        # Calculate time to reach threshold
        time_to_threshold = (threshold - current_value) / slope
        rul_seconds = max(0, time_to_threshold)
        
        # Generate forecast points
        future_times = np.arange(current_time, current_time + rul_seconds + 100, 10)
        future_values = model_lr.predict(future_times.reshape(-1, 1))
        
        forecast_df = pd.DataFrame({
            'ds_seconds': future_times,
            TEMP_COL: future_values
        })
        
        return forecast_df, rul_seconds
        
    except Exception as e:
        print(f"Linear prediction failed: {e}")
        return None, None

def explain_anomaly(df_flight, anomalies):
    """
    Explain why anomalies were detected by comparing to healthy flight averages.
    Compares anomaly points to flights 1-5 (assumed healthy) to calculate
    percentage deviations in current and temperature.
    
    Args:
        df_flight: DataFrame containing current flight data
        anomalies: DataFrame containing detected anomaly points
        
    Returns:
        DataFrame with columns: Time_Seconds, Current_A, Temperature_C,
                                Current_Dev_%, Temp_Dev_%, Explanation
    """
    try:
        # Calculate healthy flight averages (from flights without degradation)
        # Assuming flights 1-5 are healthy, flight 6 has degradation
        healthy_flights = data[data[FLIGHT_COL] != 6]
        avg_current = healthy_flights[CURRENT_COL].mean()
        avg_temp = healthy_flights[TEMP_COL].mean()
        
        explanations = []
        
        for idx, anomaly in anomalies.iterrows():
            current_val = anomaly[CURRENT_COL]
            temp_val = anomaly[TEMP_COL]
            time_val = anomaly[TIME_COL]
            
            # Calculate percentage deviations
            current_dev_pct = ((current_val - avg_current) / avg_current) * 100
            temp_dev_pct = ((temp_val - avg_temp) / avg_temp) * 100
            
            # Generate explanation
            explanations_list = []
            
            if abs(current_dev_pct) > 10:
                if current_dev_pct > 0:
                    explanations_list.append(f"Current increased by {current_dev_pct:.1f}% above normal ({current_val:.2f}A vs {avg_current:.2f}A)")
                else:
                    explanations_list.append(f"Current decreased by {abs(current_dev_pct):.1f}% below normal ({current_val:.2f}A vs {avg_current:.2f}A)")
            
            if abs(temp_dev_pct) > 10:
                if temp_dev_pct > 0:
                    explanations_list.append(f"Temperature increased by {temp_dev_pct:.1f}% above normal ({temp_val:.1f}°C vs {avg_temp:.1f}°C)")
                else:
                    explanations_list.append(f"Temperature decreased by {abs(temp_dev_pct):.1f}% below normal ({temp_val:.1f}°C vs {avg_temp:.1f}°C)")
            
            if not explanations_list:
                explanations_list.append("Minor deviation from normal operating parameters")
            
            explanation = "; ".join(explanations_list)
            
            explanations.append({
                'Time_Seconds': time_val,
                'Current_A': current_val,
                'Temperature_C': temp_val,
                'Current_Dev_%': current_dev_pct,
                'Temp_Dev_%': temp_dev_pct,
                'Explanation': explanation
            })
        
        return pd.DataFrame(explanations)
        
    except Exception as e:
        print(f"Error generating anomaly explanations: {e}")
        return pd.DataFrame()

# ==========================================
# DASHBOARD HELPER FUNCTIONS
# ==========================================
# Reusable functions for displaying dashboard components.
# These eliminate code duplication between Admin and Maintenance Engineer views.

def display_status_metrics(anomalies):
    """Display system status metrics based on anomaly detection results with glass-morphism cards."""
    col1, col2, col3 = st.columns(3)
    
    if not anomalies.empty:
        with col1:
            st.markdown("""
            <div class="metric-card status-critical">
                <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">🚨 System Status</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #ff1744;">CRITICAL</div>
                <div style="font-size: 0.75rem; color: #ff6b35; margin-top: 0.25rem;">Degradation Detected</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="metric-card status-critical">
                <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">⚠️ Anomalies</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #ff1744;">{len(anomalies)}</div>
                <div style="font-size: 0.75rem; color: #ff6b35; margin-top: 0.25rem;">Alerts Detected</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="metric-card status-critical">
                <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">📋 Recommendation</div>
                <div style="font-size: 1.2rem; font-weight: 700; color: #ff1744;">Land Immediately</div>
                <div style="font-size: 0.75rem; color: #ff6b35; margin-top: 0.25rem;">Safety Priority</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        with col1:
            st.markdown("""
            <div class="metric-card status-healthy">
                <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">✅ System Status</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #00e676;">HEALTHY</div>
                <div style="font-size: 0.75rem; color: #00e676; margin-top: 0.25rem;">Nominal Operation</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="metric-card status-healthy">
                <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">⚠️ Anomalies</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #00e676;">0</div>
                <div style="font-size: 0.75rem; color: #00e676; margin-top: 0.25rem;">No Alerts</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="metric-card status-healthy">
                <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">📋 Recommendation</div>
                <div style="font-size: 1.2rem; font-weight: 700; color: #00e676;">Continue Mission</div>
                <div style="font-size: 0.75rem; color: #00e676; margin-top: 0.25rem;">All Systems Go</div>
            </div>
            """, unsafe_allow_html=True)

def display_current_metrics(df_flight):
    """Display current telemetry values with glass-morphism cards and colored indicators."""
    col_curr1, col_curr2 = st.columns(2)
    
    current_val = df_flight[CURRENT_COL].iloc[-1]
    temp_val = df_flight[TEMP_COL].iloc[-1]
    
    # Color coding based on thresholds
    current_color = "#00e676" if current_val < 12 else "#ff6b35" if current_val < 14 else "#ff1744"
    temp_color = "#00e676" if temp_val < 50 else "#ff6b35" if temp_val < 60 else "#ff1744"
    
    with col_curr1:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">⚡ Motor Current</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: {current_color};">{current_val:.2f} A</div>
            <div style="font-size: 0.75rem; color: #8899aa; margin-top: 0.25rem;">Real-time Measurement</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col_curr2:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size: 0.85rem; color: #8899aa; margin-bottom: 0.5rem;">🔥 Motor Temperature</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: {temp_color};">{temp_val:.1f} °C</div>
            <div style="font-size: 0.75rem; color: #8899aa; margin-top: 0.25rem;">Thermal Status</div>
        </div>
        """, unsafe_allow_html=True)

def display_telemetry_charts(df_flight, anomalies):
    """Display current and temperature charts with enhanced styling and range slider."""
    # Current Chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_flight[TIME_COL], 
        y=df_flight[CURRENT_COL], 
        name="Current (Amps)", 
        line=dict(color='#00d4ff', width=2),
        hovertemplate='<b>Time: %{x}s</b><br>Current: %{y:.2f}A<extra></extra>'
    ))
    if not anomalies.empty:
        fig.add_trace(go.Scatter(
            x=anomalies[TIME_COL], 
            y=anomalies[CURRENT_COL], 
            mode='markers', 
            name="AI Anomaly Alert", 
            marker=dict(color='#ff1744', size=12, line=dict(color='#ff6b35', width=2)),
            hovertemplate='<b>⚠️ Anomaly</b><br>Time: %{x}s<br>Current: %{y:.2f}A<extra></extra>'
        ))
    fig.update_layout(
        title=dict(text="Motor Current Draw", font=dict(size=18, color='#00d4ff')),
        template="plotly_dark",
        xaxis_title="Flight Time (Seconds)",
        yaxis_title="Current (Amps)",
        font=dict(color="#e0e8f0"),
        plot_bgcolor='rgba(10, 22, 40, 0.8)',
        paper_bgcolor='rgba(10, 22, 40, 0.5)',
        hovermode='x unified',
        xaxis=dict(
            rangeslider=dict(visible=True, thickness=0.05, bgcolor='rgba(0, 212, 255, 0.1)'),
            gridcolor='rgba(0, 212, 255, 0.1)'
        ),
        yaxis=dict(gridcolor='rgba(0, 212, 255, 0.1)'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    st.plotly_chart(fig, use_container_width=True)

    # Temperature Chart
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Scatter(
        x=df_flight[TIME_COL], 
        y=df_flight[TEMP_COL], 
        name="Temp (°C)", 
        line=dict(color='#ffa502', width=2),
        hovertemplate='<b>Time: %{x}s</b><br>Temperature: %{y:.1f}°C<extra></extra>'
    ))
    if not anomalies.empty:
        fig_temp.add_trace(go.Scatter(
            x=anomalies[TIME_COL], 
            y=anomalies[TEMP_COL], 
            mode='markers', 
            name="AI Anomaly Alert", 
            marker=dict(color='#ff1744', size=12, line=dict(color='#ff6b35', width=2)),
            hovertemplate='<b>⚠️ Anomaly</b><br>Time: %{x}s<br>Temperature: %{y:.1f}°C<extra></extra>'
        ))
    # Add threshold line
    fig_temp.add_hline(
        y=70, 
        line_dash="dot", 
        line_color="#ff1744", 
        line_width=2,
        annotation_text="⚠️ Failure Threshold (70°C)",
        annotation_position="top right",
        annotation_font=dict(color="#ff1744", size=12)
    )
    fig_temp.update_layout(
        title=dict(text="Motor Temperature", font=dict(size=18, color='#00d4ff')),
        template="plotly_dark",
        xaxis_title="Flight Time (Seconds)",
        yaxis_title="Temperature (°C)",
        font=dict(color="#e0e8f0"),
        plot_bgcolor='rgba(10, 22, 40, 0.8)',
        paper_bgcolor='rgba(10, 22, 40, 0.5)',
        hovermode='x unified',
        xaxis=dict(
            rangeslider=dict(visible=True, thickness=0.05, bgcolor='rgba(0, 212, 255, 0.1)'),
            gridcolor='rgba(0, 212, 255, 0.1)'
        ),
        yaxis=dict(gridcolor='rgba(0, 212, 255, 0.1)'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    st.plotly_chart(fig_temp, use_container_width=True)

def display_anomaly_explanation(df_flight, anomalies):
    """Display collapsible section explaining why anomalies were detected."""
    if not anomalies.empty:
        st.divider()
        with st.expander("🔍 Anomaly Explanation - Why were these detected?"):
            explanations_df = explain_anomaly(df_flight, anomalies)
            if not explanations_df.empty:
                st.dataframe(explanations_df, use_container_width=True)
            else:
                st.warning("Unable to generate explanations")

def display_rul_prediction(df_flight, anomalies):
    """Display Remaining Useful Life prediction with forecast chart."""
    st.divider()
    st.subheader("⏳ Predictive Maintenance: Remaining Useful Life (RUL)")

    if len(anomalies) > 0:
        forecast_df, rul_seconds = predict_rul(df_flight)
        
        if rul_seconds is not None:
            # Format RUL display based on magnitude
            if rul_seconds > 3600:
                rul_display = f"{rul_seconds/3600:.1f} hours"
            elif rul_seconds > 60:
                rul_display = f"{rul_seconds/60:.1f} minutes"
            else:
                rul_display = f"{rul_seconds:.0f} seconds"
            
            col_pred1, col_pred2, col_pred3 = st.columns(3)
            with col_pred1:
                st.metric("⏳ Estimated Time to Failure", rul_display)
            with col_pred2:
                st.metric("🔥 Current Temperature", f"{df_flight[TEMP_COL].iloc[-1]:.1f}°C")
            with col_pred3:
                st.metric("⚡ Current Current", f"{df_flight[CURRENT_COL].iloc[-1]:.1f} A")
            
            if forecast_df is not None:
                fig_pred = go.Figure()
                fig_pred.add_trace(go.Scatter(x=df_flight[TIME_COL], y=df_flight[TEMP_COL], name="Historical Temp", line=dict(color='orange')))
                fig_pred.add_trace(go.Scatter(x=forecast_df['ds_seconds'], y=forecast_df['Temperature_C'], name="Predicted Temp", line=dict(color='red', dash='dash')))
                fig_pred.add_hline(y=70, line_dash="dot", line_color="red", annotation_text="⚠️ Failure Threshold (70°C)")
                fig_pred.update_layout(title="Temperature Forecast & Remaining Useful Life", template="plotly_dark", xaxis_title="Seconds", yaxis_title="Temperature (°C)")
                st.plotly_chart(fig_pred, use_container_width=True)
        else:
            st.warning("⚠️ Unable to predict RUL. Not enough data or no degradation trend detected.")
    else:
        st.success("✅ No degradation detected. Motor is healthy. No prediction needed.")

def display_export_section(df_flight, flight_id):
    """Display data export section with CSV download button."""
    st.divider()
    st.subheader("Export Data")
    
    # Prepare export data with anomaly scores
    export_df = df_flight[[FLIGHT_COL, TIME_COL, CURRENT_COL, TEMP_COL]].copy()
    export_df['Anomaly_Score'] = model.predict(export_df[[CURRENT_COL, TEMP_COL]])
    export_df['Anomaly_Score'] = export_df['Anomaly_Score'].map({-1: 'Anomaly', 1: 'Normal'})
    
    csv = export_df.to_csv(index=False).encode('utf-8')
    
    st.download_button(
        label="📥 Export Flight Data as CSV",
        data=csv,
        file_name=f"flight_{flight_id}_data.csv",
        mime="text/csv",
        use_container_width=True
    )

# ==========================================
# LOGIN PAGE
# ==========================================

if not st.session_state.logged_in:
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    st.markdown('<div class="login-title"><h1>✈️ AVIONAV</h1></div>', unsafe_allow_html=True)
    st.markdown('<p class="login-tagline">Intelligent Avionics Health Monitoring System</p>', unsafe_allow_html=True)

    with st.form("login_form"):
        email = st.text_input("📧 Email", placeholder="Enter your email")
        password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")

        submitted = st.form_submit_button("🚀 Login", use_container_width=True)

        if submitted:
            if email and password:
                user = check_login(email, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user[0]
                    st.session_state.user_email = user[1]
                    st.session_state.user_role = user[2]
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password")
            else:
                st.warning("⚠️ Please enter both email and password")

    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# ==========================================
# PROFILE PAGE
# ==========================================

if st.session_state.show_profile:
    st.title("👤 My Profile")
    st.markdown(f"**Email:** {st.session_state.user_email}")
    st.markdown(f"**Role:** {st.session_state.user_role}")

    st.divider()
    st.subheader("Change Email")
    new_email = st.text_input("New Email", value=st.session_state.user_email)
    if st.button("Update Email"):
        if update_own_email(st.session_state.user_id, new_email):
            st.session_state.user_email = new_email
            st.success("Email updated! Please log in again.")
            st.session_state.logged_in = False
            st.rerun()
        else:
            st.error("Email already exists")

    st.subheader("Change Password")
    current_pw = st.text_input("Current Password", type="password")
    new_pw = st.text_input("New Password", type="password")
    confirm_pw = st.text_input("Confirm New Password", type="password")
    if st.button("Update Password"):
        user = check_login(st.session_state.user_email, current_pw)
        if user:
            if new_pw == confirm_pw:
                update_own_password(st.session_state.user_id, new_pw)
                st.success("Password updated! Please log in again.")
                st.session_state.logged_in = False
                st.rerun()
            else:
                st.error("New passwords do not match")
        else:
            st.error("Current password is incorrect")

    if st.button("← Back to Dashboard"):
        st.session_state.show_profile = False
        st.rerun()
    st.stop()

# ==========================================
# MAIN APPLICATION (DASHBOARD)
# ==========================================

# Professional Header
st.markdown("""
<div style="text-align: center; padding: 2rem 0; background: linear-gradient(135deg, #1e1e2f 0%, #2a2a3b 100%); border-radius: 15px; margin-bottom: 2rem;">
    <h1 style="color: #00b4d8; margin: 0; font-size: 2.5rem;">🛸 UAV Avionics Health Monitor</h1>
    <p style="color: #888; margin: 0.5rem 0 0 0; font-size: 1.1rem;">Intelligent Health Monitoring Platform</p>
</div>
""", unsafe_allow_html=True)

# Enhanced Sidebar with User Avatar and Role Badge
user_initials = "".join([word[0].upper() for word in st.session_state.user_email.split("@")[0].split(".")])[:2].upper()
role_class_map = {
    "admin": "role-admin",
    "maintenance_engineer": "role-engineer",
    "drone_operator": "role-operator"
}
role_class = role_class_map.get(st.session_state.user_role, "role-engineer")
role_display = st.session_state.user_role.replace("_", " ").title()

st.sidebar.markdown(f"""
<div class="sidebar-user-info">
    <div class="user-avatar">{user_initials}</div>
    <div style="margin-bottom: 0.5rem;">
        <strong>{st.session_state.user_email}</strong>
    </div>
    <span class="role-badge {role_class}">{role_display}</span>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

# Profile button in sidebar
if st.sidebar.button("👤 My Profile", use_container_width=True):
    st.session_state.show_profile = True
    st.rerun()

# Logout button styled as danger
if st.sidebar.button("🚪 Logout", use_container_width=True, type="primary"):
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.user_role = None
    st.session_state.show_profile = False
    st.rerun()

st.sidebar.divider()

# AVIONAV branding
st.sidebar.markdown("""
<div style="text-align: center; padding: 1rem; color: #8899aa; font-size: 0.8rem;">
    <strong>AVIONAV</strong><br>
    <span style="font-size: 0.7rem;">Aerospace Intelligence</span>
</div>
""", unsafe_allow_html=True)

# ==========================================
# ADMIN VIEW
# ==========================================

if st.session_state.user_role == "admin":
    st.markdown("### 👑 Administrator Dashboard")
    st.divider()

    tab1, tab2, tab3 = st.tabs(["📊 Telemetry", "👥 User Management", "📈 System Logs"])

    with tab1:
        # Flight selection and data preparation
        flight_options = sorted(data[FLIGHT_COL].unique())
        flight_id = st.sidebar.selectbox("Select Flight ID", flight_options)

        df_flight = data[data[FLIGHT_COL] == flight_id].copy()
        df_flight['Anomaly_Score'] = model.predict(df_flight[features])
        anomalies = df_flight[df_flight['Anomaly_Score'] == -1]

        # Display dashboard components using helper functions
        display_status_metrics(anomalies)
        st.divider()
        display_current_metrics(df_flight)
        st.divider()
        display_telemetry_charts(df_flight, anomalies)
        display_anomaly_explanation(df_flight, anomalies)
        display_rul_prediction(df_flight, anomalies)
        display_export_section(df_flight, flight_id)

    with tab2:
        st.subheader("User Management")
        users = get_all_users()

        for user in users:
            user_id, email, role, is_active, created_at = user
            col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 3, 2, 1, 1, 1, 1])
            with col1:
                st.write(user_id)
            with col2:
                st.write(email)
            with col3:
                st.write(role)
            with col4:
                st.write("✅ Active" if is_active else "❌ Disabled")
            with col5:
                if st.button(f"🔴 Disable", key=f"disable_{user_id}"):
                    disable_user(user_id)
                    st.rerun()
            with col6:
                if st.button(f"🟢 Enable", key=f"enable_{user_id}"):
                    enable_user(user_id)
                    st.rerun()
            with col7:
                if st.button(f"🗑️ Delete", key=f"delete_{user_id}"):
                    st.session_state.delete_confirmation = user_id
                    st.rerun()
            st.divider()

        # Delete confirmation dialog
        if st.session_state.delete_confirmation is not None:
            user_to_delete = get_user_by_id(st.session_state.delete_confirmation)
            if user_to_delete:
                st.error(f"⚠️ Are you sure you want to delete user: {user_to_delete[1]}?")
                col_confirm1, col_confirm2 = st.columns(2)
                with col_confirm1:
                    if st.button("✅ Yes, Delete", key="confirm_delete"):
                        delete_user(st.session_state.delete_confirmation)
                        st.session_state.delete_confirmation = None
                        st.success("User deleted successfully!")
                        st.rerun()
                with col_confirm2:
                    if st.button("❌ Cancel", key="cancel_delete"):
                        st.session_state.delete_confirmation = None
                        st.rerun()

        st.divider()
        st.subheader("Create New User")
        new_email = st.text_input("Email", key="new_email")
        new_password = st.text_input("Password", type="password", key="new_password")
        new_role = st.selectbox("Role", ["admin", "maintenance_engineer", "drone_operator"], key="new_role")
        if st.button("➕ Create User", key="create_user_btn"):
            if new_email and new_password:
                if create_user(new_email, new_password, new_role):
                    st.success(f"User {new_email} created!")
                    st.rerun()
                else:
                    st.error("Email already exists")
            else:
                st.warning("Please fill all fields")

        st.divider()
        st.subheader("Edit User")
        users_list = get_all_users()
        user_options = {f"{u[1]} (ID: {u[0]})": u[0] for u in users_list}
        selected_user_name = st.selectbox("Select User to Edit", list(user_options.keys()), key="edit_user_select")
        selected_user_id = user_options[selected_user_name]
        selected_user = get_user_by_id(selected_user_id)

        if selected_user:
            edit_email = st.text_input("Email", value=selected_user[1], key="edit_email")
            edit_role = st.selectbox("Role", ["admin", "maintenance_engineer", "drone_operator"],
                                     index=["admin", "maintenance_engineer", "drone_operator"].index(selected_user[2]),
                                     key="edit_role")
            edit_active = st.checkbox("Active", value=selected_user[3] == 1, key="edit_active")

            if st.button("💾 Save Changes", key="save_user_btn"):
                update_user(selected_user_id, edit_email, edit_role, 1 if edit_active else 0)
                st.success(f"User {edit_email} updated!")
                st.rerun()

    with tab3:
        st.subheader("System Logs")
        st.info("📋 Full system logging will be available in future versions")

# ==========================================
# MAINTENANCE ENGINEER VIEW
# ==========================================

elif st.session_state.user_role == "maintenance_engineer":
    st.markdown("### 🔧 Maintenance Engineer Dashboard")
    st.divider()

    # Flight selection and data preparation
    flight_options = sorted(data[FLIGHT_COL].unique())
    flight_id = st.sidebar.selectbox("Select Flight ID", flight_options)

    df_flight = data[data[FLIGHT_COL] == flight_id].copy()
    df_flight['Anomaly_Score'] = model.predict(df_flight[features])
    anomalies = df_flight[df_flight['Anomaly_Score'] == -1]

    # Display dashboard components using helper functions
    display_status_metrics(anomalies)
    st.divider()
    display_current_metrics(df_flight)
    st.divider()
    st.subheader("Real-time Telemetry & AI Alerts")
    display_telemetry_charts(df_flight, anomalies)
    display_anomaly_explanation(df_flight, anomalies)
    display_rul_prediction(df_flight, anomalies)

    st.subheader("Historical Flight Data")
    st.dataframe(data[[FLIGHT_COL, TIME_COL, CURRENT_COL, TEMP_COL]].head(100), use_container_width=True)

    display_export_section(df_flight, flight_id)

# ==========================================
# DRONE OPERATOR VIEW
# ==========================================

elif st.session_state.user_role == "drone_operator":
    st.markdown("### 🎮 Drone Operator Dashboard")
    st.divider()

    flight_options = sorted(data[FLIGHT_COL].unique())
    flight_id = st.sidebar.selectbox("Select Flight ID", flight_options)

    df_flight = data[data[FLIGHT_COL] == flight_id].copy()
    df_flight['Anomaly_Score'] = model.predict(df_flight[features])
    anomalies = df_flight[df_flight['Anomaly_Score'] == -1]

    # Simplified, alert-focused view
    if not anomalies.empty:
        st.error("🚨 **CRITICAL ALERT: Motor Degradation Detected!**")
        st.warning("⚠️ **Recommendation: Land immediately**")
        
        col1, col2 = st.columns(2)
        col1.metric("⚠️ Anomalies Detected", f"{len(anomalies)}", delta_color="inverse")
        col2.metric("📊 First Anomaly At", f"{anomalies[TIME_COL].iloc[0]}s")
    else:
        st.success("✅ **SYSTEM HEALTHY**")
        st.info("No anomalies detected. Continue mission.")
        
        col1, col2 = st.columns(2)
        col1.metric("✅ System Status", "HEALTHY")
        col2.metric("⚡ Current Current", f"{df_flight[CURRENT_COL].iloc[-1]:.2f} A")

    st.divider()

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_flight[TIME_COL], y=df_flight[CURRENT_COL], name="Motor Current", line=dict(color='#00b4d8', width=2)))
    fig.add_trace(go.Scatter(x=anomalies[TIME_COL], y=anomalies[CURRENT_COL], mode='markers', name="Alert", marker=dict(color='#ff4757', size=12)))
    fig.update_layout(title="Motor Status", template="plotly_dark", xaxis_title="Flight Time (Seconds)", yaxis_title="Current (Amps)", font=dict(color="#e0e0e0"))
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PROFESSIONAL FOOTER
# ==========================================

st.divider()
st.markdown("""
<div class="footer">
    <div style="margin-bottom: 0.5rem;">
        <strong>© 2026 AVIONAV</strong> - Intelligent Avionics Health Monitoring Platform v2.0
    </div>
    <div style="font-size: 0.75rem; color: #667788;">
        Aerospace Intelligence • Predictive Maintenance • Real-time Monitoring
    </div>
</div>
""", unsafe_allow_html=True)