import pytest

from app.database import database_url


def test_database_url_from_environment(monkeypatch):
    monkeypatch.delenv("DATABASE_PASSWORD_FILE", raising=False)
    monkeypatch.setenv("DATABASE_URL", "sqlite://")

    assert database_url() == "sqlite://"


def test_database_url_from_password_file(monkeypatch, tmp_path):
    password_file = tmp_path / "password"
    password_file.write_text("test:@/password\n", encoding="utf-8")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_PASSWORD_FILE", str(password_file))
    monkeypatch.setenv("DATABASE_USER", "pilote")
    monkeypatch.setenv("DATABASE_HOST", "db")
    monkeypatch.setenv("DATABASE_NAME", "pilote")

    url = database_url()
    assert not isinstance(url, str)
    assert url.password == "test:@/password"
    assert url.host == "db"


def test_database_url_rejects_conflicting_settings(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    monkeypatch.setenv("DATABASE_PASSWORD_FILE", str(tmp_path / "password"))

    with pytest.raises(ValueError, match="either DATABASE_URL"):
        database_url()


def test_database_url_rejects_empty_password(monkeypatch, tmp_path):
    password_file = tmp_path / "password"
    password_file.write_text("\n", encoding="utf-8")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_PASSWORD_FILE", str(password_file))

    with pytest.raises(ValueError, match="password file is empty"):
        database_url()
