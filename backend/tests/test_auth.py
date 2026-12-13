import pytest

USER = {"email": "asha@example.com", "password": "s3cret-pass"}


def test_register_creates_a_normal_user(client):
    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 201
    assert response.json()["email"] == USER["email"]
    assert response.json()["role"] == "user"
    assert "password" not in response.text


def test_register_ignores_a_requested_role(client):
    response = client.post("/api/auth/register", json={**USER, "role": "admin"})

    assert response.json()["role"] == "user"


def test_register_rejects_a_duplicate_email_in_any_case(client):
    client.post("/api/auth/register", json=USER)

    response = client.post(
        "/api/auth/register", json={**USER, "email": "ASHA@example.com"}
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "body",
    [
        {"email": "not-an-email", "password": "s3cret-pass"},
        {"email": "asha@example.com", "password": "short"},
        {"email": "asha@example.com", "password": "x" * 73},
        {"email": "asha@example.com"},
    ],
)
def test_register_rejects_invalid_input(client, body):
    assert client.post("/api/auth/register", json=body).status_code == 422


def test_login_returns_a_token(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json=USER)

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


@pytest.mark.parametrize(
    "body",
    [
        {**USER, "password": "wrong-pass"},
        {**USER, "email": "nobody@example.com"},
    ],
)
def test_login_rejects_bad_credentials(client, body):
    client.post("/api/auth/register", json=USER)

    assert client.post("/api/auth/login", json=body).status_code == 401
