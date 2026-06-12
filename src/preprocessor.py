import pandas as pd
import logging
from typing import List

import src.config as config

logger = logging.getLogger(__name__)

def convert_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert 'From Date' to datetime objects."""
    try:
        df['From Date'] = pd.to_datetime(df['From Date'], errors='coerce')
        return df
    except KeyError:
        logger.error("'From Date' column not found.")
        raise
    except Exception as e:
        logger.error(f"Error converting dates: {e}")
        raise

def extract_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extract Month and Hour from date."""
    try:
        df['Month'] = df['From Date'].dt.month
        df['Hour'] = df['From Date'].dt.hour
        return df
    except AttributeError:
        logger.error("'From Date' is not a datetime object. Run convert_dates first.")
        raise
    except Exception as e:
        logger.error(f"Error extracting temporal features: {e}")
        raise

def clean_numeric_columns(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    """Convert specific columns to numeric, coercing errors."""
    for col in cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        else:
             logger.warning(f"Column {col} missing during numeric conversion.")
    return df

def interpolate_missing_values(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    """Handle missing values using grouped linear interpolation."""
    try:
        # Require Station_ID and From Date for accurate grouped interpolation
        if 'Station_ID' not in df.columns or 'From Date' not in df.columns:
             raise ValueError("Station_ID and From Date required for interpolation.")
             
        df = df.sort_values(['Station_ID', 'From Date'])
        
        # Verify columns exist before interpolation
        valid_cols = [c for c in cols if c in df.columns]
        
        df[valid_cols] = (
            df.groupby('Station_ID')[valid_cols]
              .transform(lambda x: x.interpolate(method='linear').ffill().bfill())
        )
        return df
    except Exception as e:
        logger.error(f"Error during interpolation: {e}")
        raise

def create_interaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create custom interaction features for modeling."""
    try:
        # Interaction 1: Coarse Particulate Intensity
        if 'PM10 (ug/m3)' in df.columns:
            df['Particulate_Interaction'] = df['PM10 (ug/m3)'] * 100.0
        else:
             logger.warning("Missing columns for Particulate_Interaction.")

        # Interaction 2: Wind-based Pollution Dispersal Capacity
        if 'PM10 (ug/m3)' in df.columns and 'WS (m/s)' in df.columns:
            df['Dispersal_Interaction'] = df['PM10 (ug/m3)'] / (df['WS (m/s)'] + 0.1)
        else:
             logger.warning("Missing columns for Dispersal_Interaction.")
             
        return df
    except Exception as e:
        logger.error(f"Error creating interaction features: {e}")
        raise

def run_preprocessing(input_path: str = str(config.PROCESSED_DATA_PATH), output_path: str = str(config.PROCESSED_DATA_PATH)) -> None:
    """Run the complete preprocessing pipeline."""
    try:
        logger.info(f"Loading data for preprocessing from {input_path}")
        df = pd.read_parquet(input_path)
        
        logger.info("Converting dates...")
        df = convert_dates(df)
        
        logger.info("Extracting temporal features...")
        df = extract_temporal_features(df)
        
        logger.info("Cleaning numeric columns...")
        df = clean_numeric_columns(df, config.COLS_TO_FIX)
        
        logger.info("Interpolating missing values...")
        df = interpolate_missing_values(df, config.COLS_TO_FIX)
        
        logger.info("Creating interaction features...")
        df = create_interaction_features(df)
        
        logger.info(f"Saving preprocessed data back to {output_path}")
        df.to_parquet(output_path, engine='pyarrow', compression='snappy')
        logger.info("Preprocessing completed successfully.")
        
    except FileNotFoundError:
        logger.error(f"Input file not found: {input_path}. Run data_pipeline.py first.")
    except Exception as e:
         logger.critical(f"Preprocessing failed: {e}")
         raise

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    run_preprocessing()