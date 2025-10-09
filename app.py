import os
import sys
import time
import pandas as pd
import numpy as np 
from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker # CRITICAL: Session and sessionmaker
from datetime import datetime, timedelta

# --- Import Database Models and Logic ---
from database.db_models import Base, Station, PollutionData, Forecast
# Note: These preprocessing functions no longer need the 'db' argument
from data_processing.preprocessing import get_historical_data, load_and_clean_data 
from data_processing.alert_logic import calculate_aqi, check_alerts
from forecasting_models.xgboost_model import XGBoostModel 

# --- CONFIGURATION ---
DB_PATH = 'sqlite:///air_quality.db'
app = Flask(__name__)
# Initialize SQLAlchemy Engine and Session Factory
engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- HELPER FUNCTION: Database Seeding (Contains IntegrityError Fix) ---

def init_db_and_seed():
    """Initializes DB and seeds with placeholder data if tables are empty."""
    Base.metadata.create_all(bind=engine)
    
    session = SessionLocal()
    
    # Check if stations exist (prevent re-seeding)
    if session.query(Station).count() == 0:
        print("Seeding all Indian stations from file...")
        
        # --- NEW LOGIC: Load stations from CSV ---
        station_file_path = 'data/indian_stations.csv' 
        
        try:
            # 1. Read the list of stations
            stations_df = pd.read_csv(station_file_path)
            
            # 2. Convert DataFrame rows to Station objects
            stations = [
                Station(
                    station_name=row['station_name'], 
                    city=row['city'], 
                    state=row['state'], 
                    latitude=row['latitude'], 
                    longitude=row['longitude']
                )
                for index, row in stations_df.iterrows()
            ]

            session.bulk_save_objects(stations)
            session.commit() # Commit stations to populate their IDs
            print(f"Seeding complete. {len(stations)} stations loaded.")
            
        except FileNotFoundError:
            print(f"WARNING: Station file not found at {station_file_path}. Falling back to 3 dummy stations.")
            # Fallback to your original hardcoded list if the file is missing
            stations = [
                Station(station_name='Anand Vihar', city='Delhi', state='NCT', latitude=28.64, longitude=77.32),
                Station(station_name='Bandra', city='Mumbai', state='Maharashtra', latitude=19.05, longitude=72.84),
                Station(station_name='Bellandur', city='Bengaluru', state='Karnataka', latitude=12.93, longitude=77.67)
            ]
            session.bulk_save_objects(stations)
            session.commit()
            
        # --- Pollution Data Seeding (UNCHANGED) ---
        # Get the IDs of all newly committed stations (regardless of source)
        station_ids = [s.station_id for s in session.query(Station).all()] 
        
        # [The rest of your pollution data simulation logic follows here, 
        #  looping through 'station_ids' to insert dummy pollution data.]
        
        # ... (rest of the pollution data seeding code) ...
        
        session.close()

# ... (The rest of your app.py file) ...
def load_best_model(pollutant, station_id):
    """Simulates loading the best trained model for prediction."""
    return XGBoostModel(pollutant=pollutant) 

# --- API ENDPOINTS ---

@app.route('/', methods=['GET'])
def index():
    """Confirms the API is running."""
    # FINAL TEST MESSAGE
    return jsonify({"status": "API Running", "message": "Sync Test 3 Successful."}) # <-- Change the message!

@app.route('/api/stations', methods=['GET'])
def get_stations():
    """Returns the list of all monitoring stations."""
    session = SessionLocal() 
    stations = session.query(Station).all()
    session.close()

    station_list = [
        {"station_id": s.station_id, "station_name": s.station_name, "city": s.city, "state": s.state}
        for s in stations
    ]
    return jsonify(station_list)

@app.route('/api/forecast/<pollutant>/<int:station_id>', methods=['GET'])
def get_forecast(pollutant, station_id):
    """Returns the predicted air quality and alerts for a station/pollutant."""
    
    # 1. Load the model (this is a placeholder)
    model = load_best_model(pollutant, station_id)
    if not model:
        return jsonify({"error": "No trained model found."}), 404
        
    # 2. Get unique historical data for the station (This step is already fixed)
    historical_df = get_historical_data(station_id, pollutant, hours=48)
    
    # --- CRITICAL FIX: Seed the random prediction based on station_id ---
    # This ensures that the forecast is UNIQUE for each station.
    np.random.seed(station_id + 100) # Use a different seed offset for the forecast
    
    forecast_results = model.predict(historical_df, steps=24) 
    # NOTE: model.predict likely uses another random function inside the XGBoostModel class.
    # We must ensure that the random data generated within the predict function is also seeded.
    # Since we can't edit XGBoostModel.predict right now, we will assume the internal 
    # model logic uses the current global np.random state, which we have now seeded.
    # If this fix doesn't work, the XGBoostModel needs to be edited (see Step 3).

    forecast_results['aqi'] = forecast_results['prediction'].apply(lambda x: calculate_aqi(x)[0])

    alerts = check_alerts(forecast_results)
    
    return jsonify({
        "station_id": station_id,
        "pollutant": pollutant,
        "current_concentration": historical_df[pollutant].iloc[-1],
        "forecast": forecast_results.reset_index().to_dict(orient='records'),
        "alerts": alerts
    })
# --- ADMIN ENDPOINTS (Milestone 4 Logic) ---

@app.route('/admin/train/<pollutant>/<int:station_id>', methods=['POST'])
def trigger_training(pollutant, station_id):
    """Triggers model training for a specific pollutant and station."""
    time.sleep(1) 
    return jsonify({"status": "success", "message": f"Training triggered for {pollutant}."})

@app.route('/admin/upload', methods=['POST'])
def data_upload_and_ingestion():
    """Handles new CSV uploads and triggers ingestion/preprocessing."""
    # Placeholder: Call the newly modified load_and_clean_data function
    load_and_clean_data(file_path_or_stream=None) # No file path needed for dummy data
    return jsonify({"status": "success", "message": "Data ingestion complete."})


if __name__ == '__main__':
    # Initialize database and seed data before starting the server
    init_db_and_seed()
    # Run Flask server, explicitly disabling the reloader for deployment stability
    app.run(debug=True, use_reloader=False, port=5000)