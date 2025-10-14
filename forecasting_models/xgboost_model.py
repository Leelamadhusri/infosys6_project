# forecasting_models/xgboost_model.py
import pandas as pd
import numpy as np
from datetime import timedelta

class XGBoostModel:
    def __init__(self, n_lags=24):
        self.n_lags = n_lags

    def create_time_series_features(self, df):
        """Placeholder for feature engineering"""
        df['hour'] = df.index.hour
        df['dayofweek'] = df.index.dayofweek
        return df

    def train_and_evaluate(self, data: pd.DataFrame):
        """Mock training function."""
        print("Mock model training executed.")
        return 5.5 

    def predict(self, historical_data: pd.DataFrame, steps: int):
        """
        Generates a 24-hour forecast based on the unique historical data.
        Creates realistic predictions with trends and hourly patterns.
        """
        
        pollutant = historical_data.columns[-1]
        recent_values = historical_data[pollutant].tail(6).values
        last_value = recent_values[-1]
        
        # Calculate recent trend (is pollution increasing or decreasing?)
        trend = (recent_values[-1] - recent_values[0]) / len(recent_values)
        
        # Define forecast time indices
        forecast_index = pd.date_range(
            historical_data.index[-1] + pd.Timedelta(hours=1), 
            periods=steps, 
            freq='H'
        )
        
        # Generate predictions with trend and hourly patterns
        predictions = []
        current_value = last_value
        
        for i, timestamp in enumerate(forecast_index):
            hour = timestamp.hour
            
            # Apply hourly pattern (rush hour peaks)
            if 7 <= hour <= 9 or 18 <= hour <= 20:
                hour_multiplier = 1.2   # 20% higher during rush hours
            elif 0 <= hour <= 5:
                hour_multiplier = 0.8   # 20% lower at night
            else:
                hour_multiplier = 1.0
            
            # Add trend continuation (with decay over time)
            trend_effect = trend * (1 - i/steps) * 0.5
            
            # Add random variation (±10%) - uses seed from endpoint
            random_variation = np.random.uniform(0.9, 1.1)
            
            # Calculate next prediction
            next_value = (current_value + trend_effect) * hour_multiplier * random_variation
            
            # Keep values in reasonable bounds (5 to 300)
            next_value = max(5, min(300, next_value))
            
            predictions.append(next_value)
            current_value = next_value
        
        forecast_df = pd.DataFrame(index=forecast_index, data={'prediction': predictions})
        
        return forecast_df