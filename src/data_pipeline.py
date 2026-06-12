import os
import pandas as pd
import logging
from typing import List

# Import configuration
import src.config as config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def find_common_columns(extract_path: str, all_files: List[str]) -> List[str]:
    """Find the intersection of columns across all files."""
    if not all_files:
        logger.warning("No CSV files found to determine common columns.")
        return []

    try:
        common_cols = set(pd.read_csv(os.path.join(extract_path, all_files[0]), nrows=0).columns)
        
        # Check a sample of up to 20 files for performance
        sample_size = min(len(all_files), 20)
        for file in all_files[1:sample_size]:
            next_cols = set(pd.read_csv(os.path.join(extract_path, file), nrows=0).columns)
            common_cols = common_cols.intersection(next_cols)
            
        logger.info(f"Found {len(common_cols)} core columns consistent across stations.")
        return list(common_cols)
    except Exception as e:
        logger.error(f"Error finding common columns: {e}")
        raise

def load_and_sample_data(extract_path: str, all_files: List[str], common_cols: List[str]) -> pd.DataFrame:
    """Load common columns from files and apply stratified sampling."""
    df_list = []
    
    for file in all_files:
        try:
            f_path = os.path.join(extract_path, file)
            # Only load the common columns to save memory
            temp = pd.read_csv(f_path, usecols=common_cols)
            
            # 20% Sampling to protect RAM
            temp = temp.sample(frac=config.SAMPLE_RATE, random_state=config.RANDOM_SEED)
            temp['Station_ID'] = file.replace('.csv', '')
            df_list.append(temp)
        except FileNotFoundError:
            logger.error(f"File not found: {f_path}")
        except pd.errors.EmptyDataError:
            logger.warning(f"Empty data file skipped: {file}")
        except Exception as e:
            logger.error(f"Error processing {file}: {e}")

    if not df_list:
        raise ValueError("No data was successfully loaded.")
        
    df = pd.concat(df_list, ignore_index=True)
    return df

def run_pipeline(extract_path: str = str(config.RAW_DATA_DIR), output_path: str = str(config.PROCESSED_DATA_PATH)) -> None:
    """Run the complete data ingestion pipeline."""
    try:
        logger.info(f"Starting data pipeline from source: {extract_path}")
        
        all_files = [
            f for f in os.listdir(extract_path)
            if f.endswith('.csv') and f != 'stations_info.csv'
        ]
        
        if not all_files:
             logger.warning(f"No CSV files found in {extract_path}. Place raw CSVs there to process.")
             return

        common_cols = find_common_columns(extract_path, all_files)
        
        if not common_cols:
             raise ValueError("Could not determine common columns.")
             
        df = load_and_sample_data(extract_path, all_files, common_cols)
        
        # Final Verification
        logger.info("FINALIZED DATASET SUMMARY")
        logger.info(f"Total Experience (E): {len(df)} rows")
        logger.info(f"Geographic Breadth: {df['Station_ID'].nunique()} stations")
        logger.info(f"Memory Usage: {df.memory_usage().sum() / 1024**2:.2f} MB")
        
        # Save to disk as Parquet
        logger.info(f"Saving processed data to {output_path}")
        df.to_parquet(output_path, engine='pyarrow', compression='snappy')
        logger.info("Data pipeline completed successfully.")
        
    except Exception as e:
         logger.critical(f"Data pipeline failed: {e}")
         raise

if __name__ == "__main__":
    run_pipeline()