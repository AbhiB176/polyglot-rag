# ── Build stage ───────────────────────────────────────────────────────────────
FROM python:3.11-slim AS base

WORKDIR /app

# System deps
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY backend/  backend/
COPY frontend/ frontend/
COPY start.sh  .
RUN chmod +x start.sh

# ChromaDB persistence volume
RUN mkdir -p data/chromadb

# Expose both services
EXPOSE 7860 8000

# Health check (FastAPI)
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Launch both services
CMD ["./start.sh"]
