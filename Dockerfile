FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim

COPY . /app

WORKDIR /app

RUN uv sync --frozen --no-cache

EXPOSE 8000

# Default command for running backend
CMD ["/app/.venv/bin/uvicorn", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]