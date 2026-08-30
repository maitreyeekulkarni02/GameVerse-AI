from tests.conftest import generate_game


def test_game_generation_single_prompt(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    assert game["title"] == "Neural Nexus"
    assert game["topic"] == "Machine Learning"
    assert len(game["chapters"]) == 5
    assert game["final_challenge"]["questions"]
    assert game["verification_status"] == "PENDING"
    assert 0 <= game["compatibility_score"] <= 100


def test_game_generation_photosynthesis_demo(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Photosynthesis")
    assert game["title"] == "The Lost Forest"
    assert len(game["chapters"]) == 5


def test_game_generation_unknown_topic_uses_generic_template(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Quantum Chemistry")
    assert "Quantum Chemistry" in game["title"] or "Quantum Chemistry" in game["topic"]
    assert len(game["chapters"]) == 5
    assert game["chapters"][0]["questions"]


def test_story_preview_present_before_gameplay(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Cybersecurity")
    assert game["story_preview"]
    assert len(game["story_preview"]) > 10


def test_video_generation_created_with_game(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Data Structures")
    video = game["video"]
    assert video["status"] in ("READY", "GENERATED")
    assert video["scenes"]
    assert video["duration_seconds"] > 0
    assert video["provider"] == "demo"


def test_video_retrievable_via_game_endpoint(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Probability")
    resp = client.get(f"/api/games/{game['game_id']}/video", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["game_id"] == game["game_id"]


def test_chapter_locking_only_first_chapter_unlocked(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    chapters = game["chapters"]
    assert chapters[0]["is_unlocked"] is True
    for c in chapters[1:]:
        assert c["is_unlocked"] is False


def test_chapter_locking_cannot_answer_locked_chapter(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    locked_chapter = game["chapters"][1]
    question = locked_chapter["questions"][0]
    resp = client.post(
        f"/api/games/{game['game_id']}/chapters/{locked_chapter['id']}/answer",
        headers=headers, json={"question_id": question["id"], "answer": "A"},
    )
    assert resp.status_code == 403


def test_compatibility_score_calculated(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    assert game["compatibility_score"] > 0
