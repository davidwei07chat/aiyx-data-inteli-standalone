from fastapi.testclient import TestClient


def authenticated_client(app):
    client = TestClient(app)
    setup = client.post(
        "/api/auth/setup",
        json={"username": "test-admin", "email": "test@example.com", "password": "TestPass12345"},
    )
    assert setup.status_code == 200
    login = client.post("/api/auth/login", json={"username": "test-admin", "password": "TestPass12345"})
    assert login.status_code == 200
    return client
