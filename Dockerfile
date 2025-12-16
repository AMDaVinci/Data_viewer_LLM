FROM python:3.13-bookworm

WORKDIR /app

# Install system dependencies for matplotlib
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip "uv==0.9.17"

COPY pyproject.toml .

RUN uv venv /opt/venv sync --locked --no-editable

COPY . .

ENV PATH="/app/.venv/bin:$PATH"

RUN mkdir -p src/uploads src/static/plots

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]