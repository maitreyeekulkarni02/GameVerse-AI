from tests.conftest import generate_game, complete_chapter


def test_leaderboard_returns_entries(client, student_auth):
    token, headers = student_auth
    resp = client.get("/api/leaderboard", headers=headers)
    assert resp.status_code == 200
    assert "entries" in resp.json()


def test_leaderboard_sorted_by_xp_desc(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])

    resp = client.get("/api/leaderboard", headers=headers)
    entries = resp.json()["entries"]
    xps = [e["xp"] for e in entries]
    assert xps == sorted(xps, reverse=True)


def test_my_leaderboard_position(client, student_auth):
    token, headers = student_auth
    resp = client.get("/api/leaderboard/me", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["rank"] >= 1
    assert data["total_players"] >= 1


def test_leaderboard_updates_after_xp_gain(client, student_auth):
    token, headers = student_auth
    before = client.get("/api/leaderboard/me", headers=headers).json()

    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])

    after = client.get("/api/leaderboard/me", headers=headers).json()
    assert after["xp"] > before["xp"]
