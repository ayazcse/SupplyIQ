#!/bin/sh
set -eu
python scripts/run_pipeline.py --skip-tests
exec uvicorn src.api.main:app --host 0.0.0.0 --port "${PORT:-10000}"
