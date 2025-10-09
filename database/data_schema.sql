-- database/data_schema.sql
-- Based on the Database Schema Diagram (Section 9)

CREATE TABLE IF NOT EXISTS ADMIN (
    admin_id INTEGER PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    role VARCHAR(50) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS STATION (
    station_id INTEGER PRIMARY KEY,
    station_name VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    metadata VARCHAR(1000),
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS POLLUTIONDATA (
    pollution_data_id INTEGER PRIMARY KEY,
    station_id INTEGER NOT NULL, 
    timestamp TIMESTAMP NOT NULL,
    pm25 DECIMAL(5, 2) NOT NULL,
    pm10 DECIMAL(5, 2),
    no2 DECIMAL(5, 2),
    so2 DECIMAL(5, 2),
    co DECIMAL(5, 2),
    o3 DECIMAL(5, 2),
    FOREIGN KEY (station_id) REFERENCES STATION(station_id)
);

CREATE TABLE IF NOT EXISTS FORECAST (
    forecast_id INTEGER PRIMARY KEY,
    station_id INTEGER NOT NULL,
    forecast_timestamp TIMESTAMP NOT NULL,
    forecast_model_name VARCHAR(50),
    predicted_pm25 DECIMAL(5, 2),
    predicted_pm10 DECIMAL(5, 2),
    predicted_no2 DECIMAL(5, 2),
    predicted_so2 DECIMAL(5, 2),
    FOREIGN KEY (station_id) REFERENCES STATION(station_id)
);

CREATE TABLE IF NOT EXISTS ALERT (
    alert_id INTEGER PRIMARY KEY,
    station_id INTEGER NOT NULL,
    alert_day DATE NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    alert_message VARCHAR(255),
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (station_id) REFERENCES STATION(station_id)
);