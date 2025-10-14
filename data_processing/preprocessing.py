# data_processing/preprocessing.py
import pandas as pd
from datetime import timedelta, datetime
import numpy as np
import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# Re-define SessionLocal connection here to ensure standalone functionality
DATABASE_URL = 'sqlite:///air_quality.db'
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def load_and_clean_data(file_path_or_stream=None):
    """Placeholder for CSV ingestion, cleaning, and storage."""
    print("load_and_clean_data called: Ingestion logic skipped for live testing.")
    pass 

def get_historical_data(station_id, pollutant, hours=None):
    """
    Generates unique historical data for each station based on station_id.
    This ensures every station has different pollution levels.
    """
    session = SessionLocal()
    
    # DON'T set seed here - it's already set in the Flask endpoint
    
    # Create station-specific pollution levels
    # Each station gets progressively higher pollution based on ID
    base_pollution = {
        'PM2.5': 25 + (station_id * 8),   # Station 1: 33, Station 5: 65, Station 10: 105
        'PM10': 40 + (station_id * 12),   # Station 1: 52, Station 5: 100, Station 10: 160
        'NO2': 15 + (station_id * 4),     # Station 1: 19, Station 5: 35, Station 10: 55
        'CO': 0.4 + (station_id * 0.3),   # Station 1: 0.7, Station 5: 1.9, Station 10: 3.4
        'SO2': 8 + (station_id * 3)       # Station 1: 11, Station 5: 23, Station 10: 38
    }
    
    # Get the base value for this pollutant (case-insensitive)
    pollutant_upper = pollutant.upper()
    base_value = base_pollution.get(pollutant_upper, 50)
    
    # Create variation range (±25% of base value)
    min_value = base_value * 0.75
    max_value = base_value * 1.25
    
    # Generate time series with realistic daily patterns
    time_index = pd.date_range(end=datetime.now(), periods=1000, freq='H')
    
    # Create realistic hourly pattern (pollution peaks during rush hours)
    hourly_pattern = []
    for t in time_index:
        hour = t.hour
        # Morning peak (7-9 AM) and evening peak (6-8 PM)
        if 7 <= hour <= 9 or 18 <= hour <= 20:
            multiplier = 1.3  # 30% higher during rush hours
        elif 0 <= hour <= 5:
            multiplier = 0.7  # 30% lower at night
        else:
            multiplier = 1.0
        
        # Add random variation (uses the seed set in the endpoint)
        value = np.random.uniform(min_value, max_value) * multiplier
        hourly_pattern.append(value)
    
    df = pd.DataFrame(index=time_index, data={pollutant_upper: hourly_pattern})
    
    session.close()
    
    if hours:
        return df.tail(hours)
    return df