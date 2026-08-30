import uuid


def test_registration(client):
    email = f"reg_{uuid.uuid4().hex[:8]}@test.demo"
    resp = client.post("/api/auth/register", json={
        "name": "New User", "email": email, "password": "SecurePass123", "role": "STUDENT",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["user"]["email"] == email
    assert data["user"]["role"] == "STUDENT"
    assert "access_token" in data


def test_registration_duplicate_email_rejected(client):
    email = f"dup_{uuid.uuid4().hex[:8]}@test.demo"
    payload = {"name": "Dup User", "email": email, "password": "SecurePass123", "role": "STUDENT"}
    resp1 = client.post("/api/auth/register", json=payload)
    assert resp1.status_code == 201
    resp2 = client.post("/api/auth/register", json=payload)
    assert resp2.status_code == 400


def test_login(client):
    email = f"login_{uuid.uuid4().hex[:8]}@test.demo"
    client.post("/api/auth/register", json={
        "name": "Login User", "email": email, "password": "SecurePass123", "role": "STUDENT",
    })
    resp = client.post("/api/auth/login", json={"email": email, "password": "SecurePass123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password_rejected(client):
    email = f"wrongpw_{uuid.uuid4().hex[:8]}@test.demo"
    client.post("/api/auth/register", json={
        "name": "WrongPW User", "email": email, "password": "SecurePass123", "role": "STUDENT",
    })
    resp = client.post("/api/auth/login", json={"email": email, "password": "WrongPassword"})
    assert resp.status_code == 401


def test_jwt_authentication_required(client):
    # No Authorization header
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_jwt_authentication_valid_token(client, student_auth):
    token, headers = student_auth
    resp = client.get("/api/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["role"] == "STUDENT"


def test_jwt_authentication_invalid_token_rejected(client):
    resp = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401


def test_role_authorization_student_cannot_verify_games(client, student_auth):
    token, headers = student_auth
    game = None
    resp = client.post("/api/games/generate", headers=headers,
                        json={"prompt": "Teach me Probability", "difficulty": "beginner", "domain": "education"})
    game_id = resp.json()["game_id"]
    verify_resp = client.post(f"/api/games/{game_id}/verify", headers=headers,
                               json={"decision": "verify"})
    assert verify_resp.status_code == 403


def test_role_authorization_student_cannot_access_teacher_analytics(client, student_auth):
    token, headers = student_auth
    resp = client.get("/api/analytics/class", headers=headers)
    assert resp.status_code == 403


def test_role_authorization_employee_cannot_access_teacher_controls(client, employee_auth):
    token, headers = employee_auth
    resp = client.get("/api/teachers/games", headers=headers)
    assert resp.status_code == 403
