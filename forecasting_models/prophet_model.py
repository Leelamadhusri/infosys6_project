# forecasting_models/prophet_model.py
import pandas as pd
from prophet import Prophet
from sklearn.metrics import mean_squared_error
import numpy as np
import joblib

class ProphetModel:
    def __init__(self):
        # Prophet requires the dataframe columns to be named 'ds' (datestamp) and 'y' (value)
        self.model = Prophet(interval_width=0.95, daily_seasonality=True)
        self.name = 'Prophet'

    def train_and_evaluate(self, data: pd.DataFrame):
        """Trains the Prophet model and returns the RMSE."""
        
        # 1. Prepare Data
        prophet_df = data.reset_index()
        prophet_df.columns = ['ds', 'y'] # Rename columns for Prophet
        
        # 2. Train Model
        self.model.fit(prophet_df)

        # 3. Evaluate (Simulate evaluation by cross-validation for a robust score)
        # Placeholder for full cross-validation. For quick eval:
        future = self.model.make_future_dataframe(periods=1, freq='H', include_history=True)
        forecast = self.model.predict(future)
        
        # Calculate RMSE on historical data
        merged = prophet_df.merge(forecast[['ds', 'yhat']], on='ds', how='inner')
        rmse = np.sqrt(mean_squared_error(merged['y'], merged['yhat']))
        
        # Save model artifact
        # joblib.dump(self.model, f'trained_models/{self.name}_model.pkl')
        
        return rmse

    def predict(self, historical_data: pd.DataFrame, steps: int):
        """Generates a multi-step forecast."""
        
        # Prophet doesn't need historical data for prediction, only a future dataframe
        future_dates = self.model.make_future_dataframe(periods=steps, freq='H', include_history=False)
        forecast = self.model.predict(future_dates)
        
        # Prepare output DataFrame
        forecast_df = pd.DataFrame({
            'timestamp': forecast['ds'],
            'prediction': forecast['yhat']
        })
        return forecast_df