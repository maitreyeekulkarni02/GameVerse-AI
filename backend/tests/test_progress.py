from tests.conftest import generate_game, complete_chapter


def test_progress_created_on_game_generation(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    resp = client.get(f"/api/progress/games/{game['game_id']}", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["game_id"] == game["game_id"]
    assert data["current_chapter_number"] == 1


def test_progress_updates_after_answer(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])

    resp = client.get(f"/api/progress/games/{game['game_id']}", headers=headers)
    data = resp.json()
    assert data["correct_answers"] == 1
    assert len(data["completed_chapters"]) == 1
    assert data["xp_earned"] > 0


def test_progress_list_for_all_games(client, student_auth):
    token, headers = student_auth
    generate_game(client, headers, "Teach me Machine Learning")
    generate_game(client, headers, "Teach me Photosynthesis")
    resp = client.get("/api/progress/me", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 2


def test_progress_by_topic(client, student_auth):
    token, headers = student_auth
    generate_game(client, headers, "Teach me Photosynthesis")
    resp = client.get("/api/progress/topics/Photosynthesis", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_level_endpoint(client, student_auth):
    token, headers = student_auth
    resp = client.get("/api/progress/level", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["level"] == 1
    assert data["current_xp"] == 0
