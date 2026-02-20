FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY run.py .
COPY config.yaml .
COPY data.csv .

CMD ["python", "run.py","--input", "data.csv","--config", "config.yaml","--output", "metrics.json","--log-file", "run.log"]