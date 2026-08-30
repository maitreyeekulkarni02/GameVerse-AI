from tests.conftest import generate_game, complete_chapter


def test_correct_answer_awards_xp_and_completes_chapter(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]

    result = complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])
    assert result["correct"] is True
    assert result["xp_earned"] > 0
    assert result["chapter_completed"] is True
    assert result["next_chapter_unlocked"] is True
    assert result["world_event"] == "SUN_CRYSTAL_ACTIVATED"


def test_wrong_answer_returns_explanation_and_hint_no_xp(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]

    correct_letter = None
    wrong_resp = None
    for letter in ["A", "B", "C", "D"]:
        resp = client.post(
            f"/api/games/{game['game_id']}/chapters/{ch1['id']}/answer",
            headers=headers, json={"question_id": q1["id"], "answer": letter},
        ).json()
        if not resp["correct"]:
            wrong_resp = resp
            break

    assert wrong_resp is not None
    assert wrong_resp["xp_earned"] == 0
    assert wrong_resp["explanation"]
    assert wrong_resp["hint"] is not None
    assert wrong_resp["chapter_completed"] is False
    assert wrong_resp["retry_allowed"] is True


def test_xp_calculation_matches_question_reward(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    result = complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])
    assert result["xp_earned"] == q1["xp_reward"]


def test_duplicate_xp_prevented_on_resubmission(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    result1 = complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])
    assert result1["xp_earned"] > 0

    # Resubmit the SAME correct answer -- should not award XP again
    correct_letter = None
    for letter in ["A", "B", "C", "D"]:
        resp = client.post(
            f"/api/games/{game['game_id']}/chapters/{ch1['id']}/answer",
            headers=headers, json={"question_id": q1["id"], "answer": letter},
        ).json()
        if resp["correct"]:
            correct_letter = letter
            assert resp["xp_earned"] == 0
            break
    assert correct_letter is not None


def test_mastery_increases_on_correct_answer(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    result = complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])
    assert result["mastery_change"] > 0

    progress_resp = client.get(f"/api/progress/games/{game['game_id']}", headers=headers)
    assert progress_resp.status_code == 200
    assert progress_resp.json()["mastery"] > 0


def test_confidence_increases_on_correct_decreases_on_wrong(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]

    # First try a wrong answer
    for letter in ["A", "B", "C", "D"]:
        resp = client.post(
            f"/api/games/{game['game_id']}/chapters/{ch1['id']}/answer",
            headers=headers, json={"question_id": q1["id"], "answer": letter},
        ).json()
        if not resp["correct"]:
            assert resp["confidence_change"] < 0
            break

    # Then the correct one
    result = complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])
    assert result["confidence_change"] > 0


def test_level_up_after_enough_xp(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    leveled_up_at_some_point = False

    chapters = game["chapters"]
    for ch in chapters:
        q = ch["questions"][0]
        result = complete_chapter(client, headers, game["game_id"], ch["id"], q["id"])
        if result["leveled_up"]:
            leveled_up_at_some_point = True

    fc_resp = client.get(f"/api/games/{game['game_id']}/final-challenge", headers=headers).json()
    for q in fc_resp["questions"]:
        for letter in ["A", "B", "C", "D"]:
            resp = client.post(
                f"/api/games/{game['game_id']}/final-challenge/answer",
                headers=headers, json={"question_id": q["id"], "answer": letter},
            ).json()
            if resp["correct"]:
                if resp["leveled_up"]:
                    leveled_up_at_some_point = True
                break

    assert leveled_up_at_some_point is True

    me = client.get("/api/auth/me", headers=headers).json()
    assert me["player_level"] >= 2


def test_world_event_triggered_on_chapter_completion(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Photosynthesis")
    ch1 = game["chapters"][0]
    q1 = ch1["questions"][0]
    result = complete_chapter(client, headers, game["game_id"], ch1["id"], q1["id"])
    assert result["world_event"] is not None


def test_final_challenge_completes_game_and_awards_bonus(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")

    for ch in game["chapters"]:
        q = ch["questions"][0]
        complete_chapter(client, headers, game["game_id"], ch["id"], q["id"])

    fc = client.get(f"/api/games/{game['game_id']}/final-challenge", headers=headers).json()
    assert fc["passing_score"] == 70
    assert fc["bonus_xp"] == 500

    last_result = None
    for q in fc["questions"]:
        for letter in ["A", "B", "C", "D"]:
            resp = client.post(
                f"/api/games/{game['game_id']}/final-challenge/answer",
                headers=headers, json={"question_id": q["id"], "answer": letter},
            ).json()
            if resp["correct"]:
                last_result = resp
                break

    game_status = client.get(f"/api/games/{game['game_id']}", headers=headers).json()
    assert game_status["status"] == "COMPLETED"
    assert last_result["world_event"] == "TOPIC_MASTERED"


def test_final_challenge_blocked_until_chapters_complete(client, student_auth):
    token, headers = student_auth
    game = generate_game(client, headers, "Teach me Machine Learning")
    fc = client.get(f"/api/games/{game['game_id']}/final-challenge", headers=headers).json()
    q = fc["questions"][0]
    resp = client.post(
        f"/api/games/{game['game_id']}/final-challenge/answer",
        headers=headers, json={"question_id": q["id"], "answer": "A"},
    )
    assert resp.status_code == 403
