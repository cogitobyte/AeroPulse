import os
import time
import logging
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, Dict, Any, List

# Deep Learning
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional, Conv1D, MaxPooling1D, Flatten
from tensorflow.keras.optimizers import Adam
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.preprocessing import StandardScaler

import src.config as config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Data Preparation ---

def prepare_tabular_data(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, StandardScaler]:
    """Prepare data for models that take 2D tabular input (ANN)."""
    try:
        required_cols = config.MODEL_FEATURES + [config.TARGET_COL]
        df_ml = df.dropna(subset=required_cols)
        
        X = df_ml[config.MODEL_FEATURES].values
        y = df_ml[config.TARGET_COL].values
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=config.RANDOM_SEED
        )
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train, y_test, scaler
    except Exception as e:
        logger.error(f"Error preparing tabular data: {e}")
        raise

def prepare_sequential_data(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, StandardScaler]:
    """Prepare 3D tensor data for LSTM/CNN models."""
    try:
        window_size = config.LSTM_PARAMS['lookback_window']
        X_seq, y_seq = [], []
        
        df = df.sort_values(['Station_ID', 'From Date']).dropna(subset=config.MODEL_FEATURES + [config.TARGET_COL])
        
        scaler = StandardScaler()
        df[config.MODEL_FEATURES] = scaler.fit_transform(df[config.MODEL_FEATURES])
        
        for station_id, group in df.groupby('Station_ID'):
            data = group[config.MODEL_FEATURES + [config.TARGET_COL]].values
            if len(data) > window_size:
                for i in range(len(data) - window_size):
                    X_seq.append(data[i : i + window_size, :-1]) 
                    y_seq.append(data[i + window_size, -1])     
        
        X_seq, y_seq = np.array(X_seq), np.array(y_seq)
        X_train, X_test, y_train, y_test = train_test_split(
            X_seq, y_seq, test_size=0.2, random_state=config.RANDOM_SEED
        )
        
        return X_train, X_test, y_train, y_test, scaler
    except Exception as e:
        logger.error(f"Error preparing sequential data: {e}")
        raise

# --- Model Architectures ---

def build_lstm_model(input_shape: Tuple[int, int]) -> Sequential:
    model = Sequential([
        LSTM(64, activation='relu', input_shape=input_shape),
        Dropout(0.2),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    return model

def build_bilstm_model(input_shape: Tuple[int, int]) -> Sequential:
    model = Sequential([
        Bidirectional(LSTM(64, activation='relu'), input_shape=input_shape),
        Dropout(0.2),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    return model

def build_cnn_model(input_shape: Tuple[int, int]) -> Sequential:
    model = Sequential([
        Conv1D(filters=64, kernel_size=3, activation='relu', input_shape=input_shape),
        MaxPooling1D(pool_size=2),
        Flatten(),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    return model

def build_ann_model(input_dim: int) -> Sequential:
    model = Sequential([
        Dense(128, activation='relu', input_dim=input_dim),
        Dropout(0.2),
        Dense(64, activation='relu'),
        Dense(32, activation='relu'),
        Dense(1)
    ])
    model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    return model

# --- Benchmarking Framework ---

class AQIBenchmarkManager:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = []
        self.models = {}
        self.scalers = {}

    def run_benchmark(self):
        logger.info("Starting College Presentation Model Training...")
        
        # 1. Tabular (ANN)
        X_train_t, X_test_t, y_train_t, y_test_t, tab_scaler = prepare_tabular_data(self.df)
        self.scalers['tabular'] = tab_scaler
        
        logger.info("Training ANN...")
        ann = build_ann_model(X_train_t.shape[1])
        start = time.time()
        ann.fit(X_train_t, y_train_t, epochs=10, batch_size=32, verbose=0)
        self._log_results("ANN", ann, X_test_t, y_test_t, time.time() - start)

        # 2. Sequential (LSTM, Bi-LSTM, CNN)
        X_train_s, X_test_s, y_train_s, y_test_s, seq_scaler = prepare_sequential_data(self.df)
        self.scalers['sequential'] = seq_scaler
        
        sequential_portfolio = {
            "LSTM": build_lstm_model((X_train_s.shape[1], X_train_s.shape[2])),
            "Bi-LSTM": build_bilstm_model((X_train_s.shape[1], X_train_s.shape[2])),
            "CNN": build_cnn_model((X_train_s.shape[1], X_train_s.shape[2]))
        }
        
        for name, model in sequential_portfolio.items():
            logger.info(f"Training {name}...")
            start = time.time()
            model.fit(X_train_s, y_train_s, epochs=5, batch_size=32, verbose=0)
            self._log_results(name, model, X_test_s, y_test_s, time.time() - start)

        self._finalize()

    def _log_results(self, name, model, X_test, y_test, duration):
        y_pred = model.predict(X_test, verbose=0).flatten()
        r2 = r2_score(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        self.results.append({"Model": name, "R2": r2, "RMSE": rmse, "Time": duration})
        self.models[name] = model
        logger.info(f"{name} -> R2: {r2:.4f}")

    def _finalize(self):
        summary_df = pd.DataFrame(self.results)
        print("\n" + "="*40)
        print("COLLEGE MODEL SUMMARY")
        print("="*40)
        print(summary_df.sort_values(by="R2", ascending=False).to_string(index=False))
        
        for name, model in self.models.items():
            model.save(config.ARTIFACTS_DIR / f"{name.lower().replace('-', '')}_model.h5")
        
        best_name = summary_df.loc[summary_df['R2'].idxmax()]['Model']
        self.models[best_name].save(f"{config.BEST_MODEL_PATH}.h5")
        
        joblib.dump(self.scalers['sequential'], config.ARTIFACTS_DIR / "best_scaler.pkl")
        logger.info("All artifacts saved successfully.")

def run_benchmarking():
    if not os.path.exists(config.PROCESSED_DATA_PATH):
        logger.error("Processed data missing!")
        return
    df = pd.read_parquet(config.PROCESSED_DATA_PATH)
    
    # Sampling for speed (College Presentation mode)
    if len(df) > 50000:
        logger.info(f"Large dataset detected ({len(df)} rows). Sampling 2% for speed.")
        df = df.sample(frac=0.02, random_state=config.RANDOM_SEED)
    
    AQIBenchmarkManager(df).run_benchmark()

if __name__ == "__main__":
    run_benchmarking()
