FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# System packages needed to build wheels and serve images.
RUN apt-get update && apt-get install --no-install-recommends -y \
        build-essential \
        libpq-dev \
        libjpeg-dev \
        zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first to leverage Docker layer caching.
ARG REQUIREMENTS=requirements/local.txt
COPY requirements/ requirements/
RUN pip install -r ${REQUIREMENTS}

COPY . .

COPY compose/entrypoint.sh /entrypoint.sh
COPY compose/start-web.sh /start-web.sh
RUN chmod +x /entrypoint.sh /start-web.sh

ENTRYPOINT ["/entrypoint.sh"]
