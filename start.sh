#!/usr/bin/env bash
# start.sh — Launch FastAPI + Streamlit in one container
set -e

echo "🚀 Starting FastAPI on :8000 …"
uvicorn backend.main:app --host 0.0.0.0 --port 8000 &

echo "🚀 Starting Streamlit on :7860 …"
streamlit run frontend/app.py \
  --server.port 7860 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false
