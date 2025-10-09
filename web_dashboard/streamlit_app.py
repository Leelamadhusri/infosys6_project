import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests # NEW: Library to communicate with Flask API

# --- API Configuration ---
API_URL = "http://127.0.0.1:5000"

# --- Function to fetch Indian Station Data ---
@st.cache_data(ttl=3600) # Cache for 1 hour
def get_station_data():
    """Fetches the list of Indian stations from the Flask API."""
    try:
        response = requests.get(f"{API_URL}/api/stations")
        response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching stations from API: {e}. Ensure the Flask server is running.")
        return []

# --- Configuration & Setup ---
st.set_page_config(layout="wide", page_title="AirAware: Smart Air Quality Prediction System")

# Function to simulate AQI Calculation (Milestone 3 Logic)
def calculate_aqi(concentration):
    # Simplified AQI logic based on PM2.5 (Ug/m³)
    if concentration <= 50:
        return 40, "Good", "green"
    elif concentration <= 100:
        return 68, "Moderate", "yellow"
    elif concentration <= 150:
        return 132, "Unhealthy for Sensitive Groups", "orange"
    else:
        return 250, "Unhealthy", "red"

# --- Load Indian Station Data ---
station_data = get_station_data()

if not station_data:
    st.stop() # Stop execution if no station data could be loaded

# Create mappings for the selectbox
station_names_to_id = {
    f"{s['station_name']} ({s['city']}, {s['state']})": s['station_id'] 
    for s in station_data
}
station_display_names = list(station_names_to_id.keys())


# --- Placeholder Data (Simulating Flask API Response & Database) ---
# Data will be tied to the *first* station if a selection hasn't been made yet.
# In a real app, this would be fetched from /api/forecast/<pollutant>/<station_id>

# Data for PM2.5 Forecast (24h)
time_points = [datetime.now() - timedelta(hours=i) for i in range(24)][::-1]
historical_pm25 = [45, 38, 30, 35, 42, 50, 48, 40, 32, 28, 35, 40]
forecast_pm25 = [45, 48, 52, 50, 45, 40, 38, 42, 45, 48, 50, 52] 
time_index = [t.strftime('%H:00') for t in time_points]
forecast_index = [t + timedelta(hours=12) for t in time_points[12:]] # Start forecast after 12th hour

forecast_data = pd.DataFrame({
    'Time': time_index[:12] + [t.strftime('%H:00') for t in forecast_index],
    'Concentration': historical_pm25 + forecast_pm25,
    'Type': ['Actual'] * 12 + ['Forecast'] * 12
})
# Calculate current AQI for the gauge
current_pm25 = historical_pm25[-1]
current_aqi, aqi_category, aqi_color = calculate_aqi(current_pm25)

# Data for Model Performance (Milestone 2 Logic)
model_performance_df = pd.DataFrame({
    'Pollutant': ['PM2.5', 'PM10', 'NO2', 'CO', 'SO2'],
    'ARIMA_RMSE': [5.5, 7.2, 4.5, 6.0, 4.0],
    'Prophet_RMSE': [4.8, 6.8, 3.8, 5.5, 3.5],
    'LSTM_RMSE': [4.32, 6.5, 3.21, 5.8, 2.9],
    'Best Model': ['LSTM', 'Prophet', 'LSTM', 'Prophet', 'LSTM'],
    'Best RMSE': [4.32, 6.8, 3.21, 5.5, 2.9],
    'Status': ['Active'] * 5
})

# Data for Pollutant Trends
trend_data = pd.DataFrame({
    'Day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    'PM2.5': [40, 42, 45, 50, 48, 45, 40],
    'PM10': [55, 60, 65, 75, 70, 65, 58],
    'NO2': [30, 32, 35, 38, 36, 34, 32],
    'CO': [20, 22, 25, 28, 26, 24, 22]
}).set_index('Day')

# --- Streamlit Dashboard Layout (Milestone 4 Logic) ---
st.title("Air Quality Forecasting Project Dashboard")

# 1. Controls (Sidebar)
with st.sidebar:
    st.header("Controls")
    
    # NEW: Dynamically populated selectbox for Indian Stations
    selected_station_display = st.selectbox(
        "Monitoring Station (India)", 
        options=station_display_names
    )
    
    # Map the display name back to the internal station_id
    if selected_station_display:
        selected_station_id = station_names_to_id[selected_station_display]
        st.info(f"Using Station ID: {selected_station_id}")
    else:
        # Fallback if the list is somehow empty
        selected_station_id = None

    time_range = st.selectbox("Time Range", ["Last 24 Hours", "Last 7 Days"]) 
    pollutant = st.selectbox("Pollutant", ["PM2.5", "PM10", "NO2", "CO", "SO2"]) 
    forecast_horizon = st.selectbox("Forecast Horizon", ["24 Hours", "48 Hours", "7 Days"]) 
    
    # In a real app, clicking this button would trigger the API call using selected_station_id
    if st.button("Update Dashboard", type="primary"): 
        st.success(f"Dashboard updated for Station ID {selected_station_id} and {pollutant}.")

    admin_mode = st.toggle("Admin Mode", help="Toggles the Admin Panel for retraining.") 

# 2. Main Dashboard Layout (Milestone 4 Views)
col1, col2, col3 = st.columns([1.5, 2, 2])

# --- Column 1: Current Status & Notifications ---
with col1:
    st.subheader("Current Air Quality") 
    
    # AQI Gauge Meter (Replicating the Gauge)
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = current_aqi,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "AQI", 'font': {'size': 24}}, 
        gauge = {
            'axis': {'range': [None, 300], 'tickwidth': 1, 'tickcolor': "darkgrey"},
            'bar': {'color': aqi_color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 50], 'color': 'lightgreen'},
                {'range': [50, 100], 'color': 'yellow'},
                {'range': [100, 150], 'color': 'orange'},
                {'range': [150, 200], 'color': 'red'},
                {'range': [200, 300], 'color': 'purple'}],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': current_aqi}}))
    fig_gauge.update_layout(height=250, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig_gauge, use_container_width=True)
    st.markdown(f"<h3 style='text-align: center; color: {aqi_color};'>{aqi_category}</h3>", unsafe_allow_html=True) 

    st.subheader("Alert Notifications") 
    # Replicating Alert Banners
    st.warning("⚠️ Moderate air quality expected tomorrow")
    st.success("✅ Good air quality today")
    if admin_mode:
        st.info("🔄 Model update completed: 1h ago")

# --- Column 2: PM2.5 Forecast & Pollutant Trends ---
with col2:
    st.subheader(f"{pollutant} Forecast") 
    
    # PM2.5 Forecast Plot
    fig_forecast = px.line(
        forecast_data,
        x='Time',
        y='Concentration',
        color='Type',
        color_discrete_map={'Actual': 'blue', 'Forecast': 'red'},
        labels={'Concentration': f'{pollutant} (μg/m³)'}, 
        title=f'{pollutant} 24-Hour Prediction'
    )
    # Customize line styles to match PDF (dotted for forecast)
    fig_forecast.update_traces(
        line=dict(dash='dot'), 
        selector=dict(name='Forecast')
    )
    fig_forecast.update_traces(
        line=dict(dash='solid'), 
        selector=dict(name='Actual')
    )
    fig_forecast.update_layout(legend_title_text='')
    st.plotly_chart(fig_forecast, use_container_width=True)

    st.subheader("Pollutant Trends") 
    # Pollutant Trend Plot
    fig_trends = px.line(
        trend_data.reset_index(),
        x='Day',
        y=trend_data.columns,
        labels={'value': 'Concentration (μg/m³)'},
        title='Weekly Pollutant Concentrations'
    )
    fig_trends.update_layout(legend_title_text='')
    st.plotly_chart(fig_trends, use_container_width=True)


# --- Column 3: Model Performance & EDA (Simulated Milestone 1 & 2 Views) ---
with col3:
    st.subheader("Model Performance (RMSE)") 
    
    # Convert for bar chart
    performance_melted = model_performance_df.melt(
        id_vars=['Pollutant'],
        value_vars=['ARIMA_RMSE', 'Prophet_RMSE', 'LSTM_RMSE'],
        var_name='Model',
        value_name='RMSE'
    )
    
    # Model Performance Bar Chart (Simulating Page 3 Top Left)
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
    # Best Model Table (Simulating Page 3 Bottom Left)
    st.dataframe(
        model_performance_df[['Pollutant', 'Best Model', 'Best RMSE', 'Status']].rename(
            columns={'Best RMSE': 'RMSE', 'Best Model': 'Model'}
        ),
        hide_index=True,
        use_container_width=True
    )

# --- Admin Panel for Model Retraining (Logic for Milestone 4 Admin feature) ---
if admin_mode:
    st.markdown("---")
    st.header("Admin Panel: Data Ingestion & Model Management") 
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("1. Data Ingestion") 
        uploaded_file = st.file_uploader("Upload New Historical Data (CSV)", type=['csv']) 
        if st.button("Ingest Data", help="Calls Flask API to upload new data to the database."):
            # Placeholder for actual API call
            if uploaded_file is not None:
                 st.success("Data uploaded and ingestion script is running.")
            else:
                 st.error("Please upload a file first.")
            
    with col_b:
        st.subheader("2. Model Retraining") 
        if st.button("Trigger Full Model Retraining", type="secondary", help="Calls Flask API to retrain all models."): 
            # --- Placeholder for Flask API Call (e.g., requests.post('http://flask_api/admin/train/PM2.5/{selected_station_id}')) ---
            st.warning("Retraining initiated! Check your Flask console/logs for progress.")