import argparse
import json
import logging
import os
import sys
import time
from io import StringIO

import numpy as np
import pandas as pd
import yaml


# -------------------------------------------------------
# Parse command-line arguments
# -------------------------------------------------------
def parse_arguments():
    parser = argparse.ArgumentParser(description="MLOps Technical Assessment")

    parser.add_argument(
        "--input",
        required=True,
        help="Path to input CSV file"
    )

    parser.add_argument(
        "--config",
        required=True,
        help="Path to configuration YAML file"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Path to output metrics JSON file"
    )

    parser.add_argument(
        "--log-file",
        required=True,
        help="Path to log file"
    )

    return parser.parse_args()


# -------------------------------------------------------
# Load configuration
# -------------------------------------------------------
def load_config(config_path):

    logging.info("Loading configuration file...")

    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Configuration file '{config_path}' not found."
        )

    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    if config is None:
        raise ValueError("Configuration file is empty.")

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(
                f"Missing required configuration field: {field}"
            )

    np.random.seed(config["seed"])

    logging.info("Configuration loaded successfully.")
    logging.info(f"Seed    : {config['seed']}")
    logging.info(f"Window  : {config['window']}")
    logging.info(f"Version : {config['version']}")

    return config


# -------------------------------------------------------
# Configure logging
# -------------------------------------------------------
def setup_logging(log_file):

    logging.basicConfig(
        filename=log_file,
        filemode="w",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=True
    )


# -------------------------------------------------------
# Load and validate dataset
# -------------------------------------------------------
def load_dataset(input_path):

    logging.info("Loading dataset...")

    if not os.path.exists(input_path):
        raise FileNotFoundError(
            f"Input file '{input_path}' not found."
        )

    try:
        with open(input_path, "r", encoding="utf-8") as file:
            content = file.read().strip()

        if not content:
            raise ValueError("Input CSV file is empty.")

        if content.startswith('"') and content.count('"') >= 2:
            cleaned_content = content.replace('"', "")
            df = pd.read_csv(StringIO(cleaned_content))
        else:
            df = pd.read_csv(input_path)
    except Exception as exc:
        raise ValueError("Invalid CSV format.") from exc

    if df.empty:
        raise ValueError("Input CSV file is empty.")

    if "close" not in df.columns:
        normalized_columns = [col.strip().strip('"') for col in df.columns]
        df.columns = normalized_columns

    if "close" not in df.columns:
        raise ValueError(
            "Required column 'close' is missing."
        )

    logging.info(f"Rows Loaded : {len(df)}")

    return df


# -------------------------------------------------------
# Compute Rolling Mean
# -------------------------------------------------------
def compute_rolling_mean(df, window):

    logging.info("Computing rolling mean...")

    df["rolling_mean"] = (
        df["close"]
        .rolling(window=window)
        .mean()
    )

    logging.info("Rolling mean computed successfully.")

    return df

# -------------------------------------------------------
# Generate Trading Signal
# -------------------------------------------------------
def generate_signal(df):

    logging.info("Generating trading signals...")

    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    logging.info("Signal generation completed.")

    return df

# -------------------------------------------------------
# Calculate Metrics
# -------------------------------------------------------
def calculate_metrics(df, config, start_time):

    logging.info("Calculating metrics...")

    rows_processed = len(df)

    signal_rate = df["signal"].mean()

    latency_ms = round((time.time() - start_time) * 1000)

    metrics = {
        "version": config["version"],
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(float(signal_rate), 4),
        "latency_ms": latency_ms,
        "seed": config["seed"],
        "status": "success"
    }

    logging.info(f"Rows Processed : {rows_processed}")
    logging.info(f"Signal Rate    : {signal_rate:.4f}")
    logging.info(f"Latency (ms)   : {latency_ms}")

    return metrics

# -------------------------------------------------------
# Write Metrics JSON
# -------------------------------------------------------
def write_metrics(metrics, output_path):

    logging.info("Writing metrics.json...")

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    logging.info("metrics.json written successfully.")

    # -------------------------------------------------------
# Write Error Metrics
# -------------------------------------------------------
def write_error_metrics(output_path, version, error_message):

    metrics = {
        "version": version,
        "status": "error",
        "error_message": error_message
    }

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    return metrics


# -------------------------------------------------------
# Main Function
# -------------------------------------------------------
def main():

    start_time = time.time()

    args = parse_arguments()

    setup_logging(args.log_file)

    logging.info("========== JOB STARTED ==========")

    config = {"version": "unknown", "seed": None}

    try:
        # Load configuration
        config = load_config(args.config)
        logging.info("Configuration validation completed.")

        # Load dataset
        df = load_dataset(args.input)
        logging.info("Dataset validation completed.")

        # Compute rolling mean
        df = compute_rolling_mean(df, config["window"])

        # Generate signals
        df = generate_signal(df)

        # Calculate metrics
        metrics = calculate_metrics(df, config, start_time)

        # Write metrics.json
        write_metrics(metrics, args.output)

        # Print final metrics
        print(json.dumps(metrics, indent=4))

        logging.info("========== JOB FINISHED SUCCESSFULLY ==========")

        sys.exit(0)

    except Exception as e:

        logging.exception("Job Failed")

        error_metrics = write_error_metrics(
            output_path=args.output,
            version=config.get("version", "unknown"),
            error_message=str(e)
        )

        print(json.dumps(error_metrics, indent=4))

        logging.info("========== JOB FAILED ==========")

        sys.exit(1)

    finally:
        logging.shutdown()

    df = load_dataset(args.input)
    df = compute_rolling_mean(df, config["window"])

    df = generate_signal(df)

    metrics = calculate_metrics(df, config, start_time)

    write_metrics(metrics, args.output)

    print("\nFinal Metrics\n")

    print(json.dumps(metrics, indent=4))

    

    logging.info("Configuration validation completed.")
    logging.info("Dataset validation completed.")

    logging.info("========== JOB FINISHED SUCCESSFULLY ==========")

    logging.shutdown()


if __name__ == "__main__":
    main()