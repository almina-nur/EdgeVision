import pytest

from src.database_config import database_url


def test_postgres_password_is_encoded_safely(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("POSTGRES_PASSWORD", "demo:only@local")
    url = database_url()
    assert url.password == "demo:only@local"
    assert "demo%3Aonly%40local" in url.render_as_string(hide_password=False)


def test_explicit_url_takes_precedence(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    assert database_url().get_backend_name() == "sqlite"


def test_missing_credentials_fail_closed(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL or POSTGRES_PASSWORD"):
        database_url()
