FROM python:3.13

WORKDIR /app

ENV PUTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

ENV UV_PROJECT_ENVIRONMENT="/usr/local/"
## Install system dependencies for matplotlib
#RUN apt-get update && apt-get install -y \
#    gcc \
#    g++ \
#    libpq-dev \
#    python3-dev \
#    && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip "uv==0.9.17"

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

#ENV PATH="/app/.venv/bin:$PATH"

COPY . ./

RUN mkdir -p src/uploads src/static/plots

# CMD ["uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"]