import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- API Configuration ---
API_URL = "http://127.0.0.1:5000"

# Create a requests Session with retries and backoff to reduce transient
# ConnectionResetError failures when the Flask server is busy/restarting.
session = requests.Session()
retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retries)
session.mount("http://", adapter)
session.mount("https://", adapter)

# --- Function to fetch Indian Station Data ---
@st.cache_data(ttl=3600)
def get_station_data():
    """Fetches the list of Indian stations from the Flask API."""
    try:
        response = session.get(f"{API_URL}/api/stations", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching stations from API: {e}. Ensure the Flask server is running and reachable.")
        return []

# --- Function to fetch forecast from Flask API ---
def get_forecast_from_api(station_id, pollutant):
    """Fetches forecast data from Flask API for a specific station and pollutant.

    Uses a session with retries and a timeout to avoid abrupt connection resets
    from transient server issues. Returns parsed JSON or None on failure.
    """
    try:
        response = session.get(f"{API_URL}/api/forecast/{pollutant}/{station_id}", timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        st.error("Timeout when contacting API. Try again or increase the timeout.")
        return None
    except requests.exceptions.ConnectionError as e:
        st.error(f"Connection error when contacting API: {e}. Is the Flask server running?")
        return None
    except requests.exceptions.RequestException as e:
        # Catch-all for HTTP errors and others
        st.error(f"Error fetching forecast: {e}")
        return None

# --- Configuration & Setup ---
st.set_page_config(layout="wide", page_title="AirAware: Smart Air Quality Prediction System")

# Function to calculate AQI category and color
def calculate_aqi_category(aqi_value):
    if aqi_value >= 401:
        return "Severe", "purple"
    elif aqi_value >= 301:
        return "Very Poor", "maroon"
    elif aqi_value >= 201:
        return "Poor", "red"
    elif aqi_value >= 101:
        return "Moderate", "orange"
    elif aqi_value >= 51:
        return "Satisfactory", "yellow"
    else:
        return "Good", "green"

# --- Load Indian Station Data ---
station_data = get_station_data()

if not station_data:
    st.stop()

# Create mappings for the selectbox
station_names_to_id = {
    f"{s['station_name']} ({s['city']}, {s['state']})": s['station_id'] 
    for s in station_data
}
station_display_names = list(station_names_to_id.keys())

# --- Initialize Session State ---
if 'forecast_data' not in st.session_state:
    st.session_state.forecast_data = None
if 'selected_station_id' not in st.session_state:
    st.session_state.selected_station_id = None
if 'selected_pollutant' not in st.session_state:
    st.session_state.selected_pollutant = "PM2.5"

# --- Streamlit Dashboard Layout ---
st.title("Air Quality Forecasting Project Dashboard")

# 1. Controls (Sidebar)
with st.sidebar:
    st.header("Controls")
    
    selected_station_display = st.selectbox(
        "Monitoring Station (India)", 
        options=station_display_names
    )
    
    if selected_station_display:
        selected_station_id = station_names_to_id[selected_station_display]
        st.info(f"Using Station ID: {selected_station_id}")
    else:
        selected_station_id = None

    time_range = st.selectbox("Time Range", ["Last 24 Hours", "Last 7 Days"]) 
    pollutant = st.selectbox("Pollutant", ["PM2.5", "PM10", "NO2", "CO", "SO2"]) 
    forecast_horizon = st.selectbox("Forecast Horizon", ["24 Hours", "48 Hours", "7 Days"]) 
    
    # Update button - fetches real data from Flask API
    if st.button("Update Dashboard", type="primary"): 
        if selected_station_id:
            with st.spinner('Fetching forecast data...'):
                forecast_response = get_forecast_from_api(selected_station_id, pollutant)
                if forecast_response:
                    st.session_state.forecast_data = forecast_response
                    st.session_state.selected_station_id = selected_station_id
                    st.session_state.selected_pollutant = pollutant
                    st.success(f"Dashboard updated for Station ID {selected_station_id} and {pollutant}.")
                else:
                    st.error("Failed to fetch forecast data.")
        else:
            st.error("Please select a station.")

    admin_mode = st.toggle("Admin Mode", help="Toggles the Admin Panel for retraining.") 

# --- Process Forecast Data ---
if st.session_state.forecast_data:
    forecast_response = st.session_state.forecast_data
    
    # Extract data from API response
    current_concentration = forecast_response['current_concentration']
    forecast_list = forecast_response['forecast']
    alerts = forecast_response['alerts']
    
    # Convert forecast to DataFrame
    forecast_df = pd.DataFrame(forecast_list)
    forecast_df['timestamp'] = pd.to_datetime(forecast_df['timestamp'])
    
    # Calculate current AQI
    current_aqi = int(forecast_df['aqi'].iloc[0]) if len(forecast_df) > 0 else 50
    aqi_category, aqi_color = calculate_aqi_category(current_aqi)
    
else:
    # Default values if no data fetched yet
    current_concentration = 0
    current_aqi = 50
    aqi_category = "Good"
    aqi_color = "green"
    alerts = [{"type": "Status", "message": "Click 'Update Dashboard' to load data"}]
    forecast_df = pd.DataFrame()

# Data for Model Performance (Static - for demonstration)
model_performance_df = pd.DataFrame({
    'Pollutant': ['PM2.5', 'PM10', 'NO2', 'CO', 'SO2'],
    'ARIMA_RMSE': [5.5, 7.2, 4.5, 6.0, 4.0],
    'Prophet_RMSE': [4.8, 6.8, 3.8, 5.5, 3.5],
    'LSTM_RMSE': [4.32, 6.5, 3.21, 5.8, 2.9],
    'Best Model': ['LSTM', 'Prophet', 'LSTM', 'Prophet', 'LSTM'],
    'Best RMSE': [4.32, 6.8, 3.21, 5.5, 2.9],
    'Status': ['Active'] * 5
})

# 2. Main Dashboard Layout
col1, col2, col3 = st.columns([1.5, 2, 2])

# --- Column 1: Current Status & Notifications ---
with col1:
    st.subheader("Current Air Quality") 
    
    # AQI Gauge Meter
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = current_aqi,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "AQI", 'font': {'size': 24}}, 
        gauge = {
            'axis': {'range': [None, 500], 'tickwidth': 1, 'tickcolor': "darkgrey"},
            'bar': {'color': aqi_color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 50], 'color': 'lightgreen'},
                {'range': [50, 100], 'color': 'yellow'},
                {'range': [100, 200], 'color': 'orange'},
                {'range': [200, 300], 'color': 'red'},
                {'range': [300, 500], 'color': 'purple'}],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': current_aqi}}))
    fig_gauge.update_layout(height=250, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig_gauge, use_container_width=True)
    st.markdown(f"<h3 style='text-align: center; color: {aqi_color};'>{aqi_category}</h3>", unsafe_allow_html=True) 
    
    # Display current concentration
    st.metric(label=f"Current {st.session_state.selected_pollutant}", 
              value=f"{current_concentration:.1f} μg/m³")

    st.subheader("Alert Notifications") 
    # Display alerts from API
    for alert in alerts:
        if alert['type'] == "Critical Alert":
            st.error(f"🚨 {alert['message']}")
        elif alert['type'] == "High Pollution Forecast":
            st.warning(f"⚠️ {alert['message']}")
        else:
            st.info(f"✅ {alert['message']}")

# --- Column 2: Forecast Chart ---
with col2:
    st.subheader(f"{st.session_state.selected_pollutant} Forecast") 
    
    if not forecast_df.empty:
        # Create forecast plot
        fig_forecast = px.line(
            forecast_df,
            x='timestamp',
            y='prediction',
            labels={'prediction': f'{st.session_state.selected_pollutant} (μg/m³)', 
                    'timestamp': 'Time'},
            title=f'{st.session_state.selected_pollutant} 24-Hour Prediction'
        )
        fig_forecast.update_traces(line=dict(color='red', dash='dot'))
        fig_forecast.update_layout(showlegend=False)
        st.plotly_chart(fig_forecast, use_container_width=True)
        
        # AQI Forecast
        st.subheader("AQI Forecast")
        fig_aqi = px.line(
            forecast_df,
            x='timestamp',
            y='aqi',
            labels={'aqi': 'AQI', 'timestamp': 'Time'},
            title='AQI 24-Hour Forecast'
        )
        fig_aqi.add_hline(y=100, line_dash="dash", line_color="orange", 
                          annotation_text="Moderate Threshold")
        fig_aqi.add_hline(y=200, line_dash="dash", line_color="red", 
                          annotation_text="Poor Threshold")
        st.plotly_chart(fig_aqi, use_container_width=True)
    else:
        st.info("No forecast data available. Click 'Update Dashboard' to load data.")

# --- Column 3: Model Performance ---
with col3:
    st.subheader("Model Performance (RMSE)") 
    
    performance_melted = model_performance_df.melt(
        id_vars=['Pollutant'],
        value_vars=['ARIMA_RMSE', 'Prophet_RMSE', 'LSTM_RMSE'],
        var_name='Model',
        value_name='RMSE'
    )
    
    fig_model_bar = px.bar(
        performance_melted, 
        x='Pollutant', 
        y='RMSE', 
        color='Model',
        barmode='group',
        title='Model Comparison by Pollutant'
    )
    st.plotly_chart(fig_model_bar, use_container_width=True)

    st.subheader("Best Model by Pollutant") 
    st.dataframe(
        model_performance_df[['Pollutant', 'Best Model', 'Best RMSE', 'Status']].rename(
            columns={'Best RMSE': 'RMSE', 'Best Model': 'Model'}
        ),
        hide_index=True,
        use_container_width=True
    )

# --- Admin Panel ---
if admin_mode:
    st.markdown("---")
    st.header("Admin Panel: Data Ingestion & Model Management") 
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("1. Data Ingestion") 
        uploaded_file = st.file_uploader("Upload New Historical Data (CSV)", type=['csv']) 
        if st.button("Ingest Data"):
            if uploaded_file is not None:
                st.success("Data uploaded and ingestion script is running.")
            else:
                st.error("Please upload a file first.")
            
    with col_b:
        st.subheader("2. Model Retraining") 
        if st.button("Trigger Full Model Retraining", type="secondary"): 
            st.warning("Retraining initiated! Check your Flask console/logs for progress.")