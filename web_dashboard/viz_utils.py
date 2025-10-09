# web_dashboard/viz_utils.py
import plotly.express as px
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from data_processing.alert_logic import AQI_BREAKPOINTS

def create_aqi_gauge(aqi_value, aqi_category, aqi_color):
    """
    Generates the AQI Gauge Meter visualization (Milestone 4).
    """
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=aqi_value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "AQI", 'font': {'size': 20}},
        gauge={
            'axis': {'range': [None, 300], 'tickwidth': 1},
            'bar': {'color': aqi_color},
            'steps': [
                {'range': [0, 50], 'color': 'lightgreen'},
                {'range': [50, 100], 'color': 'yellow'},
                {'range': [100, 150], 'color': 'orange'},
                {'range': [150, 200], 'color': 'red'},
                {'range': [200, 300], 'color': 'purple'}],
            'threshold': {'value': aqi_value}}))
    fig_gauge.update_layout(height=250, margin=dict(t=10, b=10, l=10, r=10))
    return fig_gauge

def plot_pollutant_correlations(data: pd.DataFrame):
    """
    Generates the Pollutant Correlations Scatter Plot (Milestone 1/EDA).
    """
    # Calculate correlation matrix
    corr_matrix = data.corr().stack().reset_index()
    corr_matrix.columns = ['Pollutant_A', 'Pollutant_B', 'Correlation']
    # Filter out self-correlations and duplicates
    corr_matrix = corr_matrix[corr_matrix['Pollutant_A'] != corr_matrix['Pollutant_B']]
    corr_matrix['pair'] = corr_matrix.apply(lambda row: tuple(sorted([row['Pollutant_A'], row['Pollutant_B']])), axis=1)
    corr_matrix.drop_duplicates(subset=['pair'], inplace=True)
    
    fig = px.scatter(
        corr_matrix, 
        x='Pollutant_A', 
        y='Pollutant_B',
        size=abs(corr_matrix['Correlation']) * 1000, 
        color='Correlation',
        color_continuous_scale=px.colors.sequential.RdBu,
        title='Pollutant Correlations'
    )
    fig.update_layout(height=400)
    return fig

def plot_distribution_analysis(data: pd.DataFrame, pollutant: str):
    """
    Generates the Distribution Analysis Histogram (Milestone 1/EDA).
    """
    # Simple histogram
    fig = px.histogram(
        data, 
        x=pollutant, 
        nbins=20, 
        title=f'Distribution Analysis of {pollutant}'
    )
    fig.update_layout(yaxis_title="Frequency")
    return fig