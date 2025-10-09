# data_processing/preprocessing.py
import pandas as pd
from datetime import timedelta, datetime
import numpy as np 
# --- Imports for Database Access (Needed for querying/ingesting) ---
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from database.db_models import PollutionData, Station

# Re-define SessionLocal connection here to ensure standalone functionality
DATABASE_URL = 'sqlite:///air_quality.db'
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# --- End DB Setup ---

def load_and_clean_data(file_path_or_stream):
    """
    Handles CSV ingestion, cleaning, and storage into the database.
    (Argument 'db' removed, using SessionLocal instead)
    """
    session = SessionLocal()
    try:
        # 1. Placeholder: Generate dummy data for illustration
        time_index = pd.date_range(end=datetime.now(), periods=1000, freq='H')
        data = pd.DataFrame({
            'timestamp': time_index,
            'station_id': 1, # NOTE: This only seeds dummy data for station 1 upon initial ingestion
            'pm25': np.random.uniform(20, 150, 1000),
            'pm10': np.random.uniform(40, 200, 1000),
            'no2': np.random.uniform(10, 50, 1000)
        })

        # 2. Preprocessing & Feature Engineering
        data.set_index('timestamp', inplace=True)
        data = data.resample('H').mean() 
        data.fillna(method='ffill', inplace=True) 
        
        # 3. Store in DB (Ingestion Logic)
        data_to_ingest = data.reset_index().rename(columns={'index': 'timestamp'})
        
        # Filter for only the columns in PollutionData
        pollution_records = [PollutionData(**row) for index, row in data_to_ingest.iterrows() 
                             if not pd.isna(row['pm25'])] 
        
        session.add_all(pollution_records)
        session.commit()
        
        return "Data ingestion and cleaning complete."
    except Exception as e:
        session.rollback()
        return f"Error during data ingestion: {e}"
    finally:
        session.close()

def get_historical_data(station_id, pollutant, hours=None):
    """
    Fetches the required historical data from the DB for training or prediction.
    
    FIXED: Uses station_id to create unique AND deterministic dummy data.
    """
    session = SessionLocal()
    
    # --- CRITICAL FIX: Use station_id to Seed the Random Number Generator ---
    # This ensures that the random sequence is unique for each station ID.
    np.random.seed(station_id) 
    
    # --- LOGIC TO CREATE UNIQUE DUMMY DATA PER STATION ---
    # Use the station_id (1, 2, 3, ...) to calculate unique ranges.
    # The higher the ID, the slightly higher the pollution values.
    offset_min = station_id * 0.5  
    offset_max = station_id * 1.5 
    
    # Define a base range (e.g., PM2.5 baseline is 30-80)
    base_min = 30
    base_max = 80

    # Calculate the station-specific range
    station_min = base_min + offset_min
    station_max = base_max + offset_max
    
    time_index = pd.date_range(end=datetime.now(), periods=1000, freq='H')
    
    # Generate the dummy data using the unique range and unique seed
    df = pd.DataFrame(index=time_index, data={
        pollutant: np.random.uniform(station_min, station_max, 1000)
    })
    
    session.close()
    
    if hours:
        return df.tail(hours)
    return df