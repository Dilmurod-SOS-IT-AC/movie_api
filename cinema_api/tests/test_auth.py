import jwt

from app.config import settings

NEW_USER = {"email": "Ali@Mail.uz", "full_name": "Ali Valiev", "password": "secret123"}


def test_register_and_login(client):
    response = client.post("/auth/register", json=NEW_USER)
    assert response.status_code == 201
    assert response.json()["email"] == "ali@mail.uz"
    assert response.json()["role"] == "user"
    assert "password" not in response.text

    response = client.post("/auth/login", data={"username": "ALI@mail.uz", "password": "secret123"})
    token = response.json()["access_token"]
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["full_name"] == "Ali Valiev"


def test_duplicate_email(client):
    client.post("/auth/register", json=NEW_USER)
    assert client.post("/auth/register", json=NEW_USER).status_code == 409


def test_too_long_email(client):
    data = NEW_USER | {"email": "a" * 300 + "@mail.uz"}
    assert client.post("/auth/register", json=data).status_code == 422


def test_wrong_password(client, user_headers):
    response = client.post("/auth/login", data={"username": "user@gmail.com", "password": "wrong-pass"})
    assert response.status_code == 401


def test_blocked_user(client, db, user_headers):
    from app.models import User
    db.query(User).update({"is_active": False})
    db.commit()
    assert client.get("/auth/me", headers=user_headers).status_code == 401


def test_bad_tokens(client):
    expired = jwt.encode({"sub": "1", "exp": 1}, settings.secret_key, algorithm="HS256")
    forged = jwt.encode({"sub": "1"}, "x" * 32, algorithm="HS256")
    for token in ("junk", expired, forged):
        response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401
    assert client.get("/auth/me").status_code == 401
