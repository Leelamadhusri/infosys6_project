# AirAware: Smart Air Quality Prediction System

This is the implementation of the Air Quality Forecasting Project, structured according to the project PDF's 4 milestones and architecture diagram.

## Project Structure

- `app.py`: Main Flask API server for model inference, training, and data ingestion.
- `web_dashboard/streamlit_app.py`: The Streamlit dashboard (Frontend) for visualization and user interaction.
- `database/`: Contains SQLAlchemy models (`db_models.py`) and schema definitions.
- `data_processing/`: Scripts for data ingestion, cleaning, feature engineering, and alert logic.
- `forecasting_models/`: Contains the implementations for ARIMA, Prophet, and LSTM time series models.
- `trained_models/`: Directory to save the best-performing models (e.g., as `.pkl` or `.h5` files).

## Setup and Running

1.  **Environment**: Ensure Python (3.8+) is installed.
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run Backend (Flask API)**:
    ```bash
    python app.py
    ```
4.  **Run Frontend (Streamlit Dashboard)**:
    ```bash
    streamlit run web_dashboard/streamlit_app.py
    ```

## Key Modules Implemented

| Milestone | Component | Technology | Description |
| :--- | :--- | :--- | :--- |
| **Milestone 1** | Data Processing | Pandas, `preprocessing.py` | Handles data cleaning and feature engineering. |
| **Milestone 2** | Model Training | ARIMA, Prophet, LSTM | Time series forecasting models evaluated using RMSE/MAE. |
| **Milestone 3** | Alert System | `alert_logic.py` | Defines AQI calculation and checks for safety threshold breaches. |
| **Milestone 4** | Web Dashboard | Streamlit, Plotly | Interactive visualization, AQI gauge, and Admin Panel. |