import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
ARTIFACTS_DIR = BASE_DIR / "artifacts"

# Ensure directories exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

# File Paths
PROCESSED_DATA_PATH = PROCESSED_DATA_DIR / "aqi_processed.parquet"
BEST_MODEL_PATH = ARTIFACTS_DIR / "best_model"

# Data Pipeline Configuration
SAMPLE_RATE = 0.20
RANDOM_SEED = 42

# Columns
COLS_TO_FIX = [
    'PM2.5 (ug/m3)',
    'PM10 (ug/m3)',
    'NO (ug/m3)',
    'NO2 (ug/m3)',
    'NOx (ppb)',
    'SO2 (ug/m3)',
    'WS (m/s)'
]

MODEL_FEATURES = [
    'PM10 (ug/m3)',
    'NO2 (ug/m3)',
    'SO2 (ug/m3)',
    'WS (m/s)',
    'Month',
    'Hour',
    'Particulate_Interaction',
    'Dispersal_Interaction'
]

TARGET_COL = 'PM2.5 (ug/m3)'

# --- Benchmarking Model Hyperparameters ---

# Deep Learning (LSTM/Sequential) Configuration
LSTM_PARAMS = {
    'lookback_window': 10,  # steps
    'batch_size': 32,
    'epochs': 1,
    'lstm_units': 50,
    'dense_units': 25,
    'dropout_rate': 0.2,
    'learning_rate': 0.001
}
