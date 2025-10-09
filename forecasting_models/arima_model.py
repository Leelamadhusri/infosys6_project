# forecasting_models/arima_model.py
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error
import numpy as np
import joblib

class ARIMAModel:
    def __init__(self, order=(5,1,0)):
        self.order = order
        self.model_fit = None
        self.name = 'ARIMA'

    def train_and_evaluate(self, data: pd.DataFrame):
        """Trains the ARIMA model and returns the RMSE."""
        # Note: ARIMA requires a stationary series. Differencing (d=1) is common.
        
        # 1. Prepare Data
        target_series = data.iloc[:, -1] # Use the last column (pollutant)
        
        # 2. Train Model (Placeholder for full hyperparameter tuning)
        model = ARIMA(target_series, order=self.order)
        self.model_fit = model.fit()

        # 3. Evaluate (Predict on training data for quick RMSE)
        start_index = len(target_series) - 100 # Evaluate last 100 points
        train_predict = self.model_fit.predict(start=start_index, end=len(target_series)-1)
        
        # Calculate RMSE
        actual = target_series.iloc[start_index:]
        rmse = np.sqrt(mean_squared_error(actual, train_predict))
        
        # Save model artifact
        # joblib.dump(self.model_fit, f'trained_models/{self.name}_model.pkl')
        
        return rmse

    def predict(self, historical_data: pd.DataFrame, steps: int):
        """Generates a forecast for 'steps' periods."""
        if not self.model_fit:
            raise Exception("Model not trained. Call train_and_evaluate first.")
        
        # Generate prediction
        forecast = self.model_fit.forecast(steps=steps)
        
        # Prepare output DataFrame
        forecast_dates = pd.date_range(start=historical_data.index[-1], periods=steps + 1, freq='H')[1:]
        
        forecast_df = pd.DataFrame({
            'timestamp': forecast_dates,
            'prediction': forecast.values
        })
        return forecast_df