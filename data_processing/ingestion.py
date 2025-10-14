# data_processing/ingestion.py
import pandas as pd
import requests
from datetime import datetime, timedelta
import numpy as np 
# Placeholder for API credentials/keys
OPENAQ_API_KEY = "YOUR_KEY"
CPCB_API_ENDPOINT = "http://cpcb.gov.in/api/..." 

# data_processing/ingestion.py
# ... (all imports remain the same) ...

# NOTE: For real-time data, you must provide a valid API key or use a public endpoint.
OPENAQ_API_KEY = "YOUR_KEY" 
OPENAQ_API_ENDPOINT = "https://api.openaq.org/v2/measurements" 

def fetch_data_from_openaq(city, station_name, station_id, days=7):
    """
    Simulates fetching recent air quality data from an external API (OpenAQ/CPCB).
    
    CRITICAL FIX: Uses station_id to generate unique dummy data for ingestion 
    if the actual API call is skipped.
    """
    print(f"Fetching data for {station_name}, {city} from the last {days} days...")
    
    # ----------------------------------------------------
    # --- OPTION A: REAL API CALL (Requires API Key/Access) ---
    # ----------------------------------------------------
    # try:
    #     end_date = datetime.now().isoformat()
    #     start_date = (datetime.now() - timedelta(days=days)).isoformat()
        
    #     params = {
    #         'location': station_name,
    #         'city': city,
    #         'date_from': start_date,
    #         'date_to': end_date,
    #         'limit': 1000,
    #         'parameter': ['pm25', 'pm10', 'no2']
    #     }
    #     response = requests.get(OPENAQ_API_ENDPOINT, params=params)
        
    #     if response.status_code == 200:
    #         results = response.json().get('results', [])
    #         # ... (Processing logic to convert results to a standard DataFrame) ...
    #         # NOTE: This processing logic is complex and skipped here for brevity.
    #         # For the project, focus on the simulation below.
    #         pass 
    # except Exception as e:
    #     print(f"Error fetching real data: {e}. Using dummy data instead.")
    # ----------------------------------------------------
    
    # ----------------------------------------------------
    # --- OPTION B: ENHANCED DUMMY DATA (Project Scope) ---
    # ----------------------------------------------------
    
    np.random.seed(station_id + 50) # Ensure a unique pattern for this station's history
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    time_index = pd.date_range(start=start_date, end=end_date, freq='H')
    
    # Generate unique data based on station_id
    offset = station_id * 5 
    
    data = pd.DataFrame({
        'timestamp': time_index,
        'pm25': np.random.uniform(30 + offset, 100 + offset, len(time_index)),
        'pm10': np.random.uniform(50 + offset, 150 + offset, len(time_index)),
        'station_name': station_name,
        'station_id': station_id
    })
    
    print(f"Simulated {len(data)} records uniquely for station {station_id}.")
    return data.set_index('timestamp')

# ... (process_uploaded_csv and other functions remain the same) ...


def process_uploaded_csv(file_stream, db):
    """
    Handles the file upload from the Admin Panel and passes it to preprocessing.
    (Called by the Flask /admin/upload endpoint)
    """
    # Use pandas to read the file stream uploaded via the API
    try:
        data = pd.read_csv(file_stream, parse_dates=['timestamp'])
        
        # Pass the raw data to the preprocessing script
        from data_processing.preprocessing import load_and_clean_data
        result = load_and_clean_data(data, db) 
        
        return {"status": "success", "message": result}
        
    except Exception as e:
        return {"status": "error", "message": f"Ingestion failed: {e}"}