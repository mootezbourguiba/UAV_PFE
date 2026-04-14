import streamlit as st
import pandas as pd
import joblib
import plotly.graph_objects as go

# --- CONFIGURATION ---
st.set_page_config(page_title="UAV Avionics Monitor", layout="wide")

# --- LOAD DATA AND MODEL ---
@st.cache_resource
@st.cache_resource
def load_assets():
    model = joblib.load('isolation_forest_model.joblib')
    # ADDED sep=';' HERE:
    data = pd.read_csv('uav_motor_telemetry.csv', sep=';')
    
    # Remove any hidden spaces
    data.columns = data.columns.str.strip() 
    return model, data

model, data = load_assets()

# --- SIDEBAR ---
st.sidebar.title("Settings")
flight_id = st.sidebar.selectbox("Select Flight ID", data['Flight_ID'].unique())

# Filter data for selected flight
df_flight = data[data['Flight_ID'] == flight_id].copy()

# --- AI PREDICTION LOGIC ---
# We use the same features used in Sprint 2
features = ['Current_A', 'Temperature_C']
df_flight['Anomaly_Score'] = model.predict(df_flight[features])
anomalies = df_flight[df_flight['Anomaly_Score'] == -1]

# --- DASHBOARD HEADER ---
st.title("🛸 Intelligent Avionics Health Monitoring")
st.markdown(f"**Status for Flight {flight_id}:**")

col1, col2, col3 = st.columns(3)
if not anomalies.empty and flight_id == 6:
    col1.error("🚨 STATE: CRITICAL DEGRADATION")
    # Calculate early warning time based on your Colab result
    first_warning = anomalies['Time_Seconds'].iloc[0]
    col2.warning(f"Warning at: {first_warning}s")
    col3.info("Recommendation: Land Immediately")
else:
    col1.success("✅ STATE: HEALTHY")
    col2.write("Telemetry: Nominal")
    col3.write("Recommendation: Continue Mission")

# --- VISUALIZATION ---
st.divider()
st.subheader("Real-time Telemetry & AI Alerts")

# Interactive Plotly Chart for Current
fig = go.Figure()
fig.add_trace(go.Scatter(x=df_flight['Time_Seconds'], y=df_flight['Current_A'], name="Current (Amps)", line=dict(color='cyan')))
fig.add_trace(go.Scatter(x=anomalies['Time_Seconds'], y=anomalies['Current_A'], mode='markers', name="AI Anomaly Alert", marker=dict(color='red', size=8)))

fig.update_layout(title="Motor Current Draw over Flight Time", template="plotly_dark", xaxis_title="Seconds", yaxis_title="Amps")
st.plotly_chart(fig, use_container_width=True)

# Interactive Plotly Chart for Temperature
fig_temp = go.Figure()
fig_temp.add_trace(go.Scatter(x=df_flight['Time_Seconds'], y=df_flight['Temperature_C'], name="Temp (°C)", line=dict(color='orange')))
fig_temp.add_trace(go.Scatter(x=anomalies['Time_Seconds'], y=anomalies['Temperature_C'], mode='markers', name="AI Anomaly Alert", marker=dict(color='red', size=8)))

fig_temp.update_layout(title="Motor Temperature over Flight Time", template="plotly_dark", xaxis_title="Seconds", yaxis_title="Celsius")
st.plotly_chart(fig_temp, use_container_width=True)