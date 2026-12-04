FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src/ ./src/
COPY config/ ./config/

RUN uv sync --frozen --no-dev

RUN mkdir -p /app/data /app/config \
    && chown 10001:10001 /app/data /app/config

USER 10001:10001

CMD ["python", "-m", "expense_tracker.server", "--transport", "http", "--host", "0.0.0.0", "--port", "8000"]
