import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import sys

def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

def write_metrics(output_path, data):
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--config', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--log-file', required=True)

    args = parser.parse_args()

    setup_logger(args.log_file)
    start_time = time.time()

    try:
        logging.info("Job started")

        # Load config
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)

        for key in ['seed', 'window', 'version']:
            if key not in config:
                raise ValueError(f"Missing config key: {key}")

        seed = config['seed']
        window = config['window']
        version = config['version']

        np.random.seed(seed)
        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        # Load dataset
        try:
            df = pd.read_csv(args.input)
        except Exception:
            raise ValueError("Invalid CSV format")

        if df.empty:
            raise ValueError("Input CSV is empty")

        if 'close' not in df.columns:
            raise ValueError("Missing 'close' column")

        logging.info(f"Rows loaded: {len(df)}")

        # Rolling mean
        df['rolling_mean'] = df['close'].rolling(window=window).mean()

        # Signal
        df['signal'] = (df['close'] > df['rolling_mean']).astype(int)

        valid_df = df.dropna()

        rows_processed = len(df)
        signal_rate = valid_df['signal'].mean()

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        logging.info(f"Metrics: {metrics}")
        logging.info("Job completed successfully")

        write_metrics(args.output, metrics)
        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)

        error_output = {
            "version": config.get('version', 'unknown') if 'config' in locals() else 'unknown',
            "status": "error",
            "error_message": str(e)
        }

        logging.error(f"Error: {str(e)}")
        logging.info("Job failed")

        write_metrics(args.output, error_output)
        print(json.dumps(error_output, indent=2))
        sys.exit(1)

if __name__ == '__main__':
    main()
