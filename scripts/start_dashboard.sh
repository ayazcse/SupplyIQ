#!/bin/sh
set -eu
python scripts/run_pipeline.py --skip-tests
exec streamlit run app/Home.py --server.port "${PORT:-10000}" --server.address 0.0.0.0
