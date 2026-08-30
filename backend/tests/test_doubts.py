from tests.conftest import generate_game


def test_doubt_submission(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    resp = client.post("/api/doubts", headers=headers, json={
        "game_id": game["game_id"], "message": "Why does the model need so much data?",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "OPEN"
    assert data["message"]


def test_doubt_answer_by_teacher(client, student_auth, teacher_auth):
    _, student_headers = student_auth
    _, teacher_headers = teacher_auth

    game = generate_game(client, student_headers, "Teach me Machine Learning")
    doubt = client.post("/api/doubts", headers=student_headers, json={
        "game_id": game["game_id"], "message": "What is overfitting exactly?",
    }).json()

    resp = client.post(
        f"/api/doubts/{doubt['id']}/answer", headers=teacher_headers,
        json={"answer": "It's when a model memorizes training data instead of generalizing."},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ANSWERED"
    assert data["answered_by"]


def test_student_cannot_answer_doubts(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    doubt = client.post("/api/doubts", headers=headers, json={
        "game_id": game["game_id"], "message": "A question",
    }).json()
    resp = client.post(f"/api/doubts/{doubt['id']}/answer", headers=headers, json={"answer": "test"})
    assert resp.status_code == 403


def test_ai_mentor_fallback_deterministic(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    resp = client.post("/api/mentor/explain", headers=headers, json={
        "game_id": game["game_id"], "message": "Why is this correct?",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["explanation"]
    assert data["source"] == "deterministic_mentor"


def test_ai_mentor_uses_question_context_when_provided(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    resp = client.post("/api/mentor/explain", headers=headers, json={
        "game_id": game["game_id"], "chapter_id": ch1["id"], "question_id": q1["id"],
        "message": "Explain this",
    })
    assert resp.status_code == 200
    assert resp.json()["related_concept"] == q1["concept"]
