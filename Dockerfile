# SupplyIQ — build image with precomputed analytics so free web instances start quickly.
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /app/data/raw /app/data/processed /app/data/synthetic /app/database /app/logs

# Generate the full reproducible demo dataset/models during image build, not web startup.
RUN python scripts/run_pipeline.py --skip-tests

EXPOSE 8000 8501
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
