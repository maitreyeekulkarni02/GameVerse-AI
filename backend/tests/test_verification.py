from tests.conftest import generate_game


def test_teacher_verification_marks_game_verified(client, student_auth, teacher_auth):
    _, student_headers = student_auth
    _, teacher_headers = teacher_auth

    game = generate_game(client, student_headers, "Teach me Machine Learning")
    resp = client.post(
        f"/api/games/{game['game_id']}/verify", headers=teacher_headers,
        json={"decision": "verify", "feedback": "Solid adventure", "compatibility_score": 90},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["decision"] == "VERIFIED"
    assert data["verifier_name"]

    game_check = client.get(f"/api/games/{game['game_id']}", headers=student_headers).json()
    assert game_check["verification_status"] == "VERIFIED"
    assert game_check["status"] == "VERIFIED"


def test_teacher_rejection(client, student_auth, teacher_auth):
    _, student_headers = student_auth
    _, teacher_headers = teacher_auth

    game = generate_game(client, student_headers, "Teach me Cybersecurity")
    resp = client.post(
        f"/api/games/{game['game_id']}/reject", headers=teacher_headers,
        json={"decision": "reject", "feedback": "Needs more clarity"},
    )
    assert resp.status_code == 200
    assert resp.json()["decision"] == "REJECTED"


def test_compatibility_score_adjustable_by_teacher(client, student_auth, teacher_auth):
    _, student_headers = student_auth
    _, teacher_headers = teacher_auth

    game = generate_game(client, student_headers, "Teach me Data Structures")
    resp = client.post(
        f"/api/games/{game['game_id']}/verify", headers=teacher_headers,
        json={"decision": "verify", "compatibility_score": 88},
    )
    assert resp.json()["compatibility_score"] == 88


def test_teachers_can_list_pending_games(client, student_auth, teacher_auth):
    _, student_headers = student_auth
    _, teacher_headers = teacher_auth

    generate_game(client, student_headers, "Teach me Probability")
    resp = client.get("/api/teachers/games?status_filter=PENDING", headers=teacher_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_student_cannot_verify(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    resp = client.post(f"/api/games/{game['game_id']}/verify", headers=headers, json={"decision": "verify"})
    assert resp.status_code == 403
