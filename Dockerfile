# One image: builds the React app, then runs the FastAPI server that also serves it.
# Build with the free photo recognizer:  docker build --build-arg WITH_VISION=1 -t smart-bazar .

FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
ARG WITH_VISION=0
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 STATIC_DIR=/app/web HF_HOME=/app/data/hf-cache
WORKDIR /app
COPY backend/requirements.txt backend/requirements-vision.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
 && if [ "$WITH_VISION" = "1" ]; then \
      pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
      && pip install --no-cache-dir -r requirements-vision.txt; \
    fi
COPY backend/ ./
COPY --from=web /web/dist ./web
RUN useradd --create-home app && mkdir -p /app/data /app/models && chown -R app /app/data /app/models
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
