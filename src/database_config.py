"""Database configuration shared by the API and MLflow services."""

import os

from sqlalchemy import URL, make_url


def database_url() -> URL:
    configured = os.getenv("DATABASE_URL")
    if configured:
        return make_url(configured)
    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Set DATABASE_URL or POSTGRES_PASSWORD before starting EdgeVision.")
    return URL.create(
        "postgresql",
        username=os.getenv("POSTGRES_USER", "edgevision"),
        password=password,
        host=os.getenv("POSTGRES_HOST", "postgres"),
        database=os.getenv("POSTGRES_DB", "edgevision"),
    )
