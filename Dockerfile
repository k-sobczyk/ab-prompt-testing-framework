# Multi-stage build for optimized image size
FROM python:3.13-slim AS builder

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./

RUN pip install --no-cache-dir \
    streamlit==1.40.0 \
    google-generativeai==0.8.0 \
    pydantic==2.10.0 \
    pydantic-settings==2.6.0 \
    python-dotenv==1.0.0 \
    pandas==2.2.0

# Stage 2: Runtime
FROM python:3.13-slim

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

RUN useradd -m -u 1000 appuser && \
    mkdir -p /app/data /app/reports && \
    chown -R appuser:appuser /app

COPY --chown=appuser:appuser app/ /app/app/
COPY --chown=appuser:appuser main.py /app/

USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health').read()"

CMD ["streamlit", "run", "app/web/streamlit_app.py", "--server.headless=true", "--server.address=0.0.0.0", "--server.port=8501"]
