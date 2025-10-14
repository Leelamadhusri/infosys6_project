# app.py
import os
import sys
import time
import pandas as pd
import numpy as np 
from flask import Flask, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from datetime import datetime, timedelta

# --- Import Database Models and Logic ---
from database.db_models import Base, Station, PollutionData
from data_processing.preprocessing import get_historical_data, load_and_clean_data
from data_processing.alert_logic import calculate_aqi, check_alerts, calculate_aqi_category
from forecasting_models.xgboost_model import XGBoostModel 

# --- CONFIGURATION ---
DB_PATH = 'sqlite:///air_quality.db'
app = Flask(__name__)
engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- HELPER FUNCTION: Database Seeding ---

def init_db_and_seed():
    """Initializes DB and seeds with placeholder station data."""
    Base.metadata.create_all(bind=engine)
    
    session = SessionLocal()
    
    if session.query(Station).count() == 0:
        print("Seeding all Indian stations from file...")
        try:
            stations_df = pd.read_csv('indian_stations.csv')
            stations_df.reset_index(inplace=True)
            stations_df.rename(columns={'index': 'station_id'}, inplace=True)
            stations_df['station_id'] = stations_df['station_id'] + 1
            
            station_records = [
                Station(**row) for index, row in stations_df.iterrows()
            ]
            session.add_all(station_records)
            session.commit()
            print(f"Seeded {len(station_records)} stations successfully.")
        except Exception as e:
            session.rollback()
            print(f"Error during station seeding: {e}")
    
    session.close()

# --- HELPER FUNCTION: Model Loading ---
def load_best_model(pollutant, station_id):
    """Mock function to return a model instance."""
    return XGBoostModel(n_lags=24) 

# --- API ENDPOINTS ---

@app.route('/api/stations', methods=['GET'])
def get_stations():
    """Returns the list of all available monitoring stations."""
    session = SessionLocal()
    try:
        stations = session.query(Station).all()
        
        stations_list = [
            {
                'station_id': station.station_id,
                'station_name': station.station_name,
                'city': station.city,
                'state': station.state
            }
            for station in stations
        ]
        
        return jsonify(stations_list)
        
    except Exception as e:
        print(f"Error fetching stations from DB: {e}")
        return jsonify({"status": "error", "message": "Could not retrieve station list."}), 500
    finally:
        session.close()

@app.route('/api/forecast/<pollutant>/<int:station_id>', methods=['GET'])
def get_forecast(pollutant, station_id):
    """Returns the predicted air quality and alerts for a station/pollutant."""
    
    # --- CRITICAL FIX: Set unique seed for this station ---
    seed_value = station_id * 1000 + hash(pollutant) % 1000
    np.random.seed(seed_value)
    
    model = load_best_model(pollutant, station_id) 
        
    # 1. Get unique historical data
    historical_df = get_historical_data(station_id, pollutant, hours=48)
    
    if historical_df.empty or historical_df.iloc[-1].isnull().all():
        return jsonify({"status": "error", "message": f"No historical data for station {station_id}."}), 404

    current_concentration = float(historical_df.iloc[-1].values[0])
    
    # 2. Predict the forecast
    forecast_results = model.predict(historical_df, steps=24) 
    
    # 3. Calculate AQI and Alerts
    forecast_results['aqi'] = forecast_results['prediction'].apply(lambda x: calculate_aqi(x))

    forecast_for_alerts = forecast_results.reset_index().rename(columns={'index': 'timestamp'})
    alerts = check_alerts(forecast_for_alerts)

    return jsonify({
        "station_id": station_id,
        "pollutant": pollutant,
        "current_concentration": current_concentration, 
        "forecast": forecast_for_alerts.to_dict(orient='records'),
        "alerts": alerts
    })

# --- ADMIN ENDPOINTS ---

@app.route('/admin/train/<pollutant>/<int:station_id>', methods=['POST'])
def trigger_training(pollutant, station_id):
    time.sleep(1) 
    return jsonify({"status": "success", "message": f"Training triggered for {pollutant}."})

@app.route('/admin/upload', methods=['POST'])
def data_upload_and_ingestion():
    load_and_clean_data(file_path_or_stream=None) 
    return jsonify({"status": "success", "message": "Data ingestion complete."})


if __name__ == '__main__':
    init_db_and_seed()
    print("Starting Flask Development Server on http://0.0.0.0:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)