#!/bin/sh
set -eu
exec streamlit run app/Home.py --server.port "${PORT:-10000}" --server.address 0.0.0.0
