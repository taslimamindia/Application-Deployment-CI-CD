import os
from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, URL
from sqlalchemy.orm import Session


def database_url() -> str | URL:
    url = os.environ.get("DATABASE_URL")
    password_file = os.environ.get("DATABASE_PASSWORD_FILE")
    if url and password_file:
        raise ValueError("Set either DATABASE_URL or DATABASE_PASSWORD_FILE, not both")
    if url:
        return url
    if not password_file:
        raise ValueError("DATABASE_URL or DATABASE_PASSWORD_FILE is required")

    password = Path(password_file).read_text(encoding="utf-8").rstrip("\r\n")
    if not password:
        raise ValueError("Database password file is empty")
    return URL.create(
        "postgresql+psycopg",
        username=os.environ["DATABASE_USER"],
        password=password,
        host=os.environ["DATABASE_HOST"],
        database=os.environ["DATABASE_NAME"],
    )


@lru_cache
def get_engine() -> Engine:
    return create_engine(database_url())


def get_session() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session