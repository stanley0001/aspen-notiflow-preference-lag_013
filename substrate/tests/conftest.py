import pytest
from fastapi.testclient import TestClient

from notiflow import auth as auth_module
from notiflow import models
from notiflow.main import app


@pytest.fixture(autouse=True)
def _reset_state():
    models.store.reset()
    models.seed(models.store)
    auth_module._clear_tokens()
    yield


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def admin_token(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture()
def alice_token(client):
    response = client.post("/auth/login", json={"username": "alice", "password": "alice123"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture()
def bob_token(client):
    response = client.post("/auth/login", json={"username": "bob", "password": "bob123"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture()
def auth_header():
    def _make(token):
        return {"Authorization": f"Bearer {token}"}

    return _make
