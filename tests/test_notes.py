import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import get_session
from app.main import app
from app.models import Base


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_create_and_list_notes(client):
    response = client.post("/notes", json={"titre": "Première note"})
    assert response.status_code == 201
    assert response.json() == {"id": 1, "titre": "Première note"}

    response = client.get("/notes")
    assert response.status_code == 200
    assert response.json() == [{"id": 1, "titre": "Première note"}]


def test_empty_title_is_rejected(client):
    response = client.post("/notes", json={"titre": ""})
    assert response.status_code == 422