# Mini MLOps Pipeline — Signal Generation

## Overview

This project implements a miniature MLOps-style batch pipeline that demonstrates:

- Reproducible execution using configuration files
- Data processing with rolling statistics
- Trading signal generation
- Structured metrics output
- Comprehensive logging
- Robust error handling
- Docker-based deployment

The pipeline processes cryptocurrency OHLCV data, computes rolling mean statistics on closing prices, generates trading signals, and outputs machine-readable metrics.

---

## Project Structure
```
mlops-task/
│
├── run.py # Main pipeline script
├── config.yaml # Configuration file
├── data.csv # Input dataset
├── requirements.txt # Python dependencies
├── Dockerfile # Container configuration
├── metrics.json # Example output metrics
├── run.log # Example log file
└── README.md # Documentation
```


---

## Pipeline Workflow

The pipeline performs the following steps:

1. Load configuration parameters from `config.yaml`
2. Load and validate input dataset (`data.csv`)
3. Compute rolling mean on `close` price
4. Generate signals:
   - `1` if close > rolling mean
   - `0` otherwise
5. Compute metrics:
   - Total rows processed
   - Signal rate
   - Execution latency
6. Log execution details
7. Save metrics as JSON output

---

## Setup Instructions

### Install Dependencies

```
pip install -r requirements.txt
```
---

### Local Execution

Run the pipeline:
```
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```
This generates:
```
metrics.json — structured metrics output
run.log — execution logs
```

---

### Docker Instructions
Build Docker image
```
docker build -t mlops-task .
```
Run container
```
docker run --rm mlops-task
```

---

### Expected Output
metrics.json (success example)
```
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.49,
  "latency_ms": 120,
  "seed": 42,
  "status": "success"
}
```
Error output example
```
{
  "version": "v1",
  "status": "error",
  "error_message": "Description of error"
}
```

---
### Required packages:
- python 3.11
- numpy==2.4.2
- pandas==3.0.1
- PyYAML==6.0.3
- Docker
---

### Error Handling
The pipeline handles the following scenarios:
- Missing input file
- Invalid CSV format
- Empty input file
- Missing required columns (close)
- Invalid configuration structure
  
All errors are logged and returned in structured JSON format.

---

### Logging
The system logs:
- Job start and completion
- Configuration details
- Data ingestion information
- Processing steps
- Metrics summary
- Errors and exceptions
  
Logs follow a structured timestamped format.
