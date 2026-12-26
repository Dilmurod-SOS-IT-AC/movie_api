import os
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["SECRET_KEY"] = "test-key-only-for-pytest-0123456789"

from app.clock import now_local
from app.database import Base, get_db
from app.main import app
from app.models import Movie, Role, Screening
from app.schemas import UserCreate
from app.services.auth_service import AuthService

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False)


@pytest.fixture
def db():
    Base.metadata.create_all(engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(engine)

@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


def make_user(db, email: str, role: Role = Role.user):
    user = AuthService(db).register(
        UserCreate(email=email, full_name="test user", password="password123")
    )

    user.role = role.value
    db.commit()
    return user

def login(client, email: str) -> dict:
    response = client.post("/auth/login", data={"username": email, "password": "password123"})
    return {"Authorization": f"Bearer {response.json()["access_token"]}"}

@pytest.fixture
def user_headers(client, db):
    make_user(db, "user@gmail.com")
    return login(client, "user@gmail.com")


@pytest.fixture
def admin_headers(client, db):
    make_user(db, "admin@gmail.com", role=Role.admin)
    return login(client, "admin@gmail.com")

@pytest.fixture
def screening(db):
    movie = Movie(title="movie1", description="", duration_minutes=120)
    db.add(movie)
    db.commit()
    s = Screening(movie_id=movie.id, hall="Zal 1", start_time=now_local() + timedelta(days=1), 
                                        price=50000, total_seats=25)
    db.add(s)
    db.commit()
    return s

@pytest.fixture
def past_screening(db, screening):
    s = Screening(movie_id=screening.movie.id, hall="Zal 2", start_time=now_local() - timedelta(days=1), 
                                        price=50000, total_seats=25)
    db.add(s)
    db.commit()
    return s
