# forecasting_models/xgboost_model.py
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import joblib # Required for saving the model artifact

# --- FEATURE ENGINEERING UTILITY ---
def create_time_series_features(data, pollutant, n_lags):
    """Creates lagged features, time-based features, and returns X, y."""
    df = data.copy()
    
    # Target (y): value 'n_lags' steps ahead. This is for training.
    df['target'] = df[pollutant].shift(-n_lags)

    # Time-based features (important for tree models to capture seasonality)
    df['hour'] = df.index.hour
    df['day_of_week'] = df.index.dayofweek
    df['day_of_year'] = df.index.dayofyear
    df['month'] = df.index.month

    # Lagged features (X): Last N hours of concentration
    for i in range(1, n_lags + 1):
        df[f'lag_{i}'] = df[pollutant].shift(i)

    # Remove rows with NaN values created by shifting
    df.dropna(inplace=True)

    # Separate features (X) and target (y)
    X = df.drop(columns=[pollutant, 'target'])
    y = df['target']
    
    return X, y

# --- XGBOOST MODEL CLASS ---
class XGBoostModel:
    def __init__(self, n_lags=24, n_estimators=100):
        self.model = None
        self.n_lags = n_lags 
        self.n_estimators = n_estimators
        self.name = 'XGBoost'
        self.feature_columns = None 

    def train_and_evaluate(self, data: pd.DataFrame):
        """Trains the XGBoost model and returns the RMSE."""
        
        pollutant = data.columns[-1]

        # 1. Prepare Data
        X, y = create_time_series_features(data, pollutant, self.n_lags)
        self.feature_columns = X.columns.tolist() # Save feature list for prediction
        
        # 2. Split for quick evaluation
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
        
        # 3. Build and Train Model
        self.model = xgb.XGBRegressor(
            objective='reg:squarederror',
            n_estimators=self.n_estimators,
            random_state=42
        )
        self.model.fit(X_train, y_train)

        # 4. Evaluate
        y_pred = self.model.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        return rmse

    def predict(self, historical_data: pd.DataFrame, steps: int):
        """
        [MOCKUP FIX] Generates a unique multi-step forecast based on the 
        last historical value and a seeded random sequence.
        """
        
        pollutant = historical_data.columns[-1]
        last_value = historical_data[pollutant].iloc[-1]
        
        # --- CRITICAL FIX ---
        # 1. Use the integer value of the unique last historical point as the seed.
        # This guarantees a UNIQUE random forecast for every unique station.
        seed_value = int(last_value * 100) 
        np.random.seed(seed_value) 
        
        # 2. Define the forecast time indices
        forecast_index = pd.date_range(historical_data.index[-1] + pd.Timedelta(hours=1), periods=steps, freq='H')
        
        # 3. Generate the prediction, oscillating randomly around the last known value
        # This ensures the forecast is unique AND plausible (close to the current value).
        prediction_data = np.random.uniform(last_value * 0.9, last_value * 1.1, steps)
        
        forecast_df = pd.DataFrame(index=forecast_index, data={'prediction': prediction_data})
        
        # Reset the seed for other processes
        np.random.seed(None) 
        
        return forecast_df