FROM ghcr.io/astral-sh/uv:alpine AS builder

ARG PYTHON_VERSION=3.12

ENV UV_COMPILE_BYTECODE=1 \
	UV_LINK_MODE=copy \
	UV_PYTHON_INSTALL_DIR=/opt/python

RUN uv python install ${PYTHON_VERSION}

WORKDIR /app

COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project --frozen || uv sync --no-dev --no-install-project

COPY app ./app
RUN uv sync --no-dev --frozen || uv sync --no-dev


FROM alpine:latest AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1 \
	PATH="/app/.venv/bin:/opt/python/bin:$PATH"

WORKDIR /app

RUN addgroup -S appuser && adduser -S -G appuser appuser \
	&& mkdir -p /app/uploads && chown -R appuser:appuser /app

COPY --from=builder /opt/python /opt/python
COPY --from=builder --chown=appuser:appuser /app/.venv /app/.venv
COPY --from=builder --chown=appuser:appuser /app/app /app/app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
	CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--loop", "app.core.event_loop:new_event_loop"]
