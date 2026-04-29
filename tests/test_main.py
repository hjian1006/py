from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_root_returns_hello_world() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}


def test_hello_returns_name() -> None:
    response = client.get("/hello/Alice")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello Alice"}
