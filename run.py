import argparse
import pandas as pd
import numpy as np
import yaml
import json
import logging
import os
import time
import sys

def load_config(path):
    """
    Load and validate configuration from YAML file.
    Args:
        path (str): path to config.yaml
    Return:
        dict: configuration dictionary
    Raises:
        FileNotFoundError: if config file does not exist
        ValueError: if required fields are missing
    """
    if not os.path.exists(path):
        raise FileNotFoundError("Config file not found")

    with open(path, "r") as f:
        config = yaml.safe_load(f)

    required = ["seed", "window", "version"] # required config fields
    for key in required:
        if key not in config:
            raise ValueError("Invalid config structure")

    return config

def load_data(path):
    """
    Load and validate input CSV data.
    Ensures:
        - file exists
        - valid CSV structure
        - non-empty dataset
        - required 'close' column present
    Args:
        path (str): path to CSV file
    Return:
        pandas.DataFrame: loaded dataset"""
    if not os.path.exists(path):
        raise FileNotFoundError("Missing input file")

    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        raise ValueError("Empty input file")
    except Exception:
        raise ValueError("Invalid CSV format")

    if df.empty:
        raise ValueError("Input file is empty")

    if len(df.columns) == 1:
        raise ValueError("Invalid CSV format")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    return df

def compute_signals(df, window):
    """
    Compute rolling mean and generate trading signals
    signal logic:
        1: close price > rolling mean
        0: otherwise
    Args:
        df (DataFrame): input dataset
        window (int): rolling window size
    Returns:
        DataFrame: dataset with rolling mean and signal columns
    """
    logging.info(f"Rolling mean calculation with window={window}")

    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    logging.info("Generating signals")
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    return df

def calculate_metrics(df, version, seed, latency):
    """
    compute output metrics for the pipeline.
    Args:
        df (DataFrame): processed dataset
        version (str): pipeline version
        seed (int): random seed used
        latency (float): execution time in milliseconds
    Returns:
        dict: Structure metrics output
    """
    rows_processed = len(df)
    signal_rate = df["signal"].mean()

    return {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": float(signal_rate),
        "latency_ms": int(latency),
        "seed": seed,
        "status": "success"
    }

def save_json(data, path):
    """
    save dictionary as formatted JSON file.
    args:
        data (dict): Data to save
        path (str): output file path
    """
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def setup_logging(log_path):
    """
    configure logging for pipeline execution
    Args: log_path (str): path to log file
    """
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

def main(args):
    start_time = time.time()

    try:
        setup_logging(args.log_file)
        logging.info("Job started")

        config = load_config(args.config)
        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        np.random.seed(seed) # ensure reproducibility

        df = load_data(args.input)
        logging.info(f"Data loaded: {len(df)} rows")

        df = compute_signals(df, window)
        logging.info("Signals generated")

        latency = (time.time() - start_time) * 1000
        metrics = calculate_metrics(df, version, seed, latency)

        logging.info(
            f"Metrics: signal_rate={metrics['value']}, rows_processed={metrics['rows_processed']}"
        )

        save_json(metrics, args.output)
        logging.info(f"Job completed successfully in {int(latency)}ms")

        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        error_output = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        logging.error(str(e))
        save_json(error_output, args.output)
        print(json.dumps(error_output, indent=2))
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()
    main(args)