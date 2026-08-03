# MLOps Technical Assessment

## Project Overview

This project implements a minimal MLOps-style batch processing pipeline in Python.

The application:

- Loads configuration from YAML
- Reads OHLCV data from CSV
- Computes rolling mean on the `close` column
- Generates a binary trading signal
- Produces structured metrics in JSON
- Writes detailed logs
- Runs locally and inside Docker

---

## Project Structure

```
.
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── README.md
├── metrics.json
└── run.log
```

---

## Requirements

- Python 3.9+
- Docker Desktop

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Local Execution

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Docker Build

```bash
docker build -t mlops-task .
```

---

## Docker Run

```bash
docker run --rm mlops-task
```

---

## Example Output

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 28,
    "seed": 42,
    "status": "success"
}
```