#!/usr/bin/env bash
# Block startup until Postgres and Redis are accepting connections. Compose
# health checks cover most cases, but this keeps one-off `docker compose run`
# invocations from racing the datastores.
set -euo pipefail

python << 'PY'
import os
import sys
import time

import psycopg
import redis

def wait(name, check, attempts=30, delay=1.0):
    for _ in range(attempts):
        try:
            check()
            print(f"{name} is ready")
            return
        except Exception as exc:  # noqa: BLE001
            print(f"waiting for {name}: {exc}")
            time.sleep(delay)
    print(f"{name} did not become available in time")
    sys.exit(1)

db_url = os.environ.get("DATABASE_URL", "postgres://postgres:postgres@db:5432/blog")
redis_url = os.environ.get("REDIS_URL", "redis://redis:6379/0")

wait("postgres", lambda: psycopg.connect(db_url).close())
wait("redis", lambda: redis.from_url(redis_url).ping())
PY

exec "$@"
