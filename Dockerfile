FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ANONYMIZED_TELEMETRY=False \
    OMP_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 worker
COPY requirements.txt ./
RUN if [ "$(dpkg --print-architecture)" = amd64 ]; then \
      pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.4.0; \
    fi && pip install --no-cache-dir -r requirements.txt && pip check
COPY engine/*.py ./engine/
COPY bot/*.py ./bot/
RUN mkdir -p runtime /home/worker/.cache && chown worker:worker runtime /home/worker/.cache
USER worker
HEALTHCHECK --interval=30s --timeout=5s --start-period=180s --retries=3 CMD ["python", "-m", "bot.health"]
CMD ["python", "-m", "bot.telegram_bot"]
