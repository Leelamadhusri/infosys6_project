# data_processing/alert_logic.py
import pandas as pd

# Define AQI breakpoint ranges and corresponding categories (Simplified Central Pollution Control Board logic)
# [cite: 41, 161]
AQI_BREAKPOINTS = {
    'Good': (0, 50, 'green'),
    'Moderate': (51, 100, 'yellow'),
    'Unhealthy for Sensitive Groups': (101, 150, 'orange'),
    'Unhealthy': (151, 200, 'red'),
    'Very Unhealthy': (201, 300, 'purple'),
    'Hazardous': (301, 500, 'maroon')
}

def calculate_aqi_category(concentration, pollutant='pm25'):
    """Calculates the AQI category based on pollutant concentration."""
    # NOTE: Full AQI calculation is complex (linear interpolation between breakpoints).
    # This is a simplified lookup for PM2.5 concentration (ug/m3).
    if concentration <= 50:
        return 40, 'Good'
    elif concentration <= 100:
        return 68, 'Moderate'
    elif concentration <= 150:
        return 132, 'Unhealthy for Sensitive Groups'
    elif concentration <= 250:
        return 210, 'Very Unhealthy'
    else:
        return 350, 'Hazardous'

def calculate_aqi(concentration):
    """Placeholder for complex AQI calculation to get a single number."""
    # Use the simplified logic above to return the number
    aqi_num, _ = calculate_aqi_category(concentration)
    return aqi_num

def check_alerts(forecast_df: pd.DataFrame):
    """
    Checks the forecast for predicted high-risk days/periods and generates alerts.
    (Milestone 3: Highlight days predicted to breach safe air levels) [cite: 42, 162]
    """
    alerts = []
    
    # Find days where the predicted AQI crosses the 'Moderate' threshold (AQI > 100)
    high_risk_forecast = forecast_df[forecast_df['aqi'] > 100]

    if not high_risk_forecast.empty:
        # Alert 1: Unhealthy forecast
        first_alert_time = high_risk_forecast['timestamp'].iloc[0].strftime('%Y-%m-%d %H:%M')
        alerts.append({
            'type': 'warning',
            'message': f"⚠️ Unhealthy air quality predicted starting at {first_alert_time}."
        })
    
    # Alert 2: General Status
    if forecast_df['aqi'].mean() > 60:
        alerts.append({
            'type': 'info',
            'message': "❗ Moderate air quality expected for the forecast period."
        })
    else:
        alerts.append({
            'type': 'success',
            'message': "✅ Air quality expected to be generally Good."
        })

    return alerts