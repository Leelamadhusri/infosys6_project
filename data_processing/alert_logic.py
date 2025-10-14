# data_processing/alert_logic.py
import pandas as pd
from datetime import datetime

def calculate_aqi(concentration: float, pollutant: str = 'PM2.5') -> int:
    """
    Calculates a numerical AQI value based on pollutant concentration.
    Uses simplified CPCB breakpoints for PM2.5.
    """
    # Use CPCB breakpoints for PM2.5
    if concentration <= 30:
        aqi = concentration * (50/30)
    elif concentration <= 60:
        aqi = 51 + (concentration - 30) * (50/30)
    elif concentration <= 90:
        aqi = 101 + (concentration - 60) * (100/30)
    elif concentration <= 120:
        aqi = 201 + (concentration - 90) * (100/30)
    elif concentration <= 250:
        aqi = 301 + (concentration - 120) * (100/130)
    else:  # > 250
        aqi = 401 + (concentration - 250) * (100/150)

    # Cap the AQI at 500
    return max(0, min(500, int(round(aqi))))

def calculate_aqi_category(aqi_value: int) -> str:
    """
    Determines the AQI category based on the numerical AQI value (CPCB standards).
    """
    if aqi_value >= 401:
        return "Severe"
    elif aqi_value >= 301:
        return "Very Poor"
    elif aqi_value >= 201:
        return "Poor"
    elif aqi_value >= 101:
        return "Moderate"
    elif aqi_value >= 51:
        return "Satisfactory"
    else:
        return "Good"

def check_alerts(forecast_data: pd.DataFrame, threshold_aqi: int = 201) -> list:
    """
    Checks the forecast data for potential air quality alerts.
    The forecast_data must have 'aqi' and 'timestamp' columns.
    """
    alerts = []
    
    # Ensure timestamp is datetime
    if 'timestamp' in forecast_data.columns:
        forecast_data['timestamp'] = pd.to_datetime(forecast_data['timestamp'])
    
    # 1. Check for immediate severe pollution (AQI >= 401)
    severe_alert_forecast = forecast_data[forecast_data['aqi'] >= 401]
    if not severe_alert_forecast.empty:
        first_crossing = severe_alert_forecast.iloc[0]
        alerts.append({
            "type": "Critical Alert",
            "message": f"AQI is predicted to reach 'Severe' ({int(first_crossing['aqi'])}) at {first_crossing['timestamp'].strftime('%Y-%m-%d %H:%M')}. Minimize outdoor exposure.",
            "timestamp": first_crossing['timestamp'].isoformat(),
            "aqi_category": "Severe"
        })

    # 2. Check for crossing the general alert threshold (e.g., entering 'Poor' category)
    high_alert_forecast = forecast_data[forecast_data['aqi'] >= threshold_aqi]
    if not high_alert_forecast.empty and not any(a['type'] == "Critical Alert" for a in alerts):
        first_crossing = high_alert_forecast.iloc[0]
        category = calculate_aqi_category(int(first_crossing['aqi']))
        alerts.append({
            "type": "High Pollution Forecast",
            "message": f"AQI is forecasted to enter the '{category}' category ({int(first_crossing['aqi'])}) starting at {first_crossing['timestamp'].strftime('%Y-%m-%d %H:%M')}.",
            "timestamp": first_crossing['timestamp'].isoformat(),
            "aqi_category": category
        })
    
    if not alerts:
        alerts.append({
            "type": "Status", 
            "message": "No major pollution alerts forecasted in the next 24 hours."
        })

    return alerts