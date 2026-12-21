# Asisten Tilang (MP4). Image PUBLIK: jangan pernah menaruh key di ARG/ENV; key hanya lewat `docker run --env-file`.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src:/app \
    HF_HOME=/app/models \
    FASTEMBED_CACHE_PATH=/app/models \
    GRADIO_ANALYTICS_ENABLED=False \
    HF_HUB_DISABLE_TELEMETRY=1 \
    LANGSMITH_TRACING=false \
    GRADIO_SERVER_NAME=0.0.0.0 \
    LLM_MODEL=nvidia/nemotron-3.5-super-vl:free

WORKDIR /app
RUN useradd --create-home appuser

# torch CPU dulu: torch dari PyPI membawa CUDA (image jadi berlipat besar).
COPY requirements-docker.txt .
RUN pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements-docker.txt

# Index lokal (955 chunk) dibangun sekali di sini; sekaligus mengunduh MiniLM + BM25 ke /app/models.
COPY src src
COPY data data
RUN python -m asisten_tilang.cli build-index \
    && chown -R appuser /app/index /app/models

# Runtime tidak menghubungi Hugging Face.
ENV HF_HUB_OFFLINE=1
COPY frontend frontend
COPY scripts/evaluate.py scripts/evaluate.py

USER appuser
EXPOSE 7860
ENTRYPOINT ["python", "-m", "asisten_tilang.cli"]
CMD ["ui"]
