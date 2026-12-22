FROM mwader/static-ffmpeg:7.1 AS ffmpeg

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY --from=ffmpeg /ffmpeg /usr/local/bin/ffmpeg

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt && \
    find /usr/local/lib/python3.11/site-packages -name "*.pyc" -delete && \
    rm -rf /root/.cache /tmp/*

COPY harness_engine.py /app/harness_engine.py
COPY backend /app/backend

RUN mkdir -p /app/inputs /app/outputs /app/logs /app/temp_clips

EXPOSE 8000

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
