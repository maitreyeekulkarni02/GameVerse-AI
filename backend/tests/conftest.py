import os
import sys
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Use a dedicated temp SQLite file for the whole test session so tests are
# isolated from the real dev/demo database.
TEST_DB_FD, TEST_DB_PATH = tempfile.mkstemp(suffix=".db")
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"

from app.core.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402

engine = create_engine(f"sqlite:///{TEST_DB_PATH}", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    try:
        os.close(TEST_DB_FD)
    except Exception:
        pass
    try:
        os.remove(TEST_DB_PATH)
    except Exception:
        pass


@pytest.fixture()
def client():
    return TestClient(app)


def register_and_login(client, email, name="Test User", role="STUDENT", password="TestPass123"):
    client.post("/api/auth/register", json={
        "name": name, "email": email, "password": password, "role": role,
    })
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    token = resp.json()["access_token"]
    return token, {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def student_auth(client):
    import uuid
    email = f"student_{uuid.uuid4().hex[:8]}@test.demo"
    token, headers = register_and_login(client, email, "Student Tester", "STUDENT")
    return token, headers


@pytest.fixture()
def teacher_auth(client):
    import uuid
    email = f"teacher_{uuid.uuid4().hex[:8]}@test.demo"
    token, headers = register_and_login(client, email, "Teacher Tester", "TEACHER")
    return token, headers


@pytest.fixture()
def trainer_auth(client):
    import uuid
    email = f"trainer_{uuid.uuid4().hex[:8]}@test.demo"
    token, headers = register_and_login(client, email, "Trainer Tester", "TRAINER")
    return token, headers


@pytest.fixture()
def employee_auth(client):
    import uuid
    email = f"employee_{uuid.uuid4().hex[:8]}@test.demo"
    token, headers = register_and_login(client, email, "Employee Tester", "CORPORATE_EMPLOYEE")
    return token, headers


def generate_game(client, headers, prompt="Teach me Machine Learning"):
    resp = client.post("/api/games/generate", headers=headers, json={
        "prompt": prompt, "difficulty": "beginner", "domain": "education",
    })
    assert resp.status_code == 201, resp.text
    return resp.json()


def complete_chapter(client, headers, game_id, chapter_id, question_id):
    """Try each option until the correct one is found; returns the final (correct) response."""
    for letter in ["A", "B", "C", "D"]:
        resp = client.post(
            f"/api/games/{game_id}/chapters/{chapter_id}/answer",
            headers=headers, json={"question_id": question_id, "answer": letter},
        )
        data = resp.json()
        if data.get("correct"):
            return data
    raise AssertionError("No correct answer found among A-D")
