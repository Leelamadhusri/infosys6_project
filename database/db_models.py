from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime 

# --- CRITICAL FIX: Base definition ---
Base = declarative_base()
# ------------------------------------

# --- 2. STATION TABLE ---
class Station(Base):
    __tablename__ = 'STATION'
    station_id = Column(Integer, primary_key=True)
    station_name = Column(String(100), nullable=False)
    city = Column(String(50), nullable=False)
    state = Column(String(50), nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

# --- 3. POLLUTIONDATA TABLE ---
class PollutionData(Base):
    __tablename__ = 'POLLUTIONDATA'
    pollution_data_id = Column(Integer, primary_key=True)
    station_id = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    pm25 = Column(Float, nullable=False)
    pm10 = Column(Float, nullable=False)
    no2 = Column(Float)
    co = Column(Float)
    so2 = Column(Float)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
# --- 4. FORECAST TABLE ---
class Forecast(Base):
    __tablename__ = 'FORECAST'
    forecast_id = Column(Integer, primary_key=True)
    station_id = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    pollutant = Column(String(10), nullable=False)
    predicted_value = Column(Float, nullable=False)
    model_name = Column(String(50), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)