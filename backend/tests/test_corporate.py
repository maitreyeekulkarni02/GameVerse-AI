def _seed_banking_scenario(db_session):
    from app.services.corporate_service import seed_corporate_demo
    return seed_corporate_demo(db_session)


def _get_or_seed_scenario(client, headers):
    resp = client.get("/api/corporate/scenarios", headers=headers)
    scenarios = resp.json()
    banking = next((s for s in scenarios if s["title"] == "Banking Fraud Detection"), None)
    if banking:
        return banking

    # Seed it directly via the service using the app's test DB session.
    from tests.conftest import TestingSessionLocal
    db = TestingSessionLocal()
    try:
        from app.services.corporate_service import seed_corporate_demo
        scenario = seed_corporate_demo(db)
        return {
            "id": scenario.id, "title": scenario.title, "domain": scenario.domain.value,
            "questions": scenario.questions,
        }
    finally:
        db.close()


def test_corporate_scenario_creation_by_trainer(client, trainer_auth):
    token, headers = trainer_auth
    resp = client.post("/api/corporate/scenarios", headers=headers, json={
        "title": "Test Compliance Scenario",
        "domain": "COMPLIANCE",
        "description": "A test compliance scenario.",
        "learning_objectives": ["Understand compliance basics"],
        "scenario": "You must review a compliance case.",
        "decision_points": [{"title": "Review", "description": "Review the case."}],
        "questions": [{
            "question_text": "What should you do first?",
            "options": ["A) Ignore it", "B) Review the facts", "C) Panic", "D) Delete records"],
            "correct_answer": "B",
            "explanation": "Always review the facts first.",
            "concept": "compliance basics",
        }],
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Test Compliance Scenario"
    assert data["domain"] == "COMPLIANCE"
    assert len(data["questions"]) == 1
    assert "id" in data["questions"][0]


def test_banking_fraud_demo_scenario_exists(client, employee_auth):
    token, headers = employee_auth
    scenario = _get_or_seed_scenario(client, headers)
    assert scenario["title"] == "Banking Fraud Detection"
    assert scenario["domain"] == "BANKING"


def test_corporate_skill_assessment_scoring(client, employee_auth):
    token, headers = employee_auth
    scenario = _get_or_seed_scenario(client, headers)
    scenario_id = scenario["id"]

    full = client.get(f"/api/corporate/scenarios/{scenario_id}", headers=headers).json()
    questions = full["questions"]
    assert len(questions) >= 1

    q = questions[0]
    correct_resp = None
    for letter in ["A", "B", "C", "D"]:
        resp = client.post(
            f"/api/corporate/scenarios/{scenario_id}/answer", headers=headers,
            json={"question_id": q["id"], "answer": letter},
        ).json()
        if resp["correct"]:
            correct_resp = resp
            break
    assert correct_resp is not None
    assert correct_resp["skill_score"] > 0
    assert correct_resp["correct_count"] == 1


def test_corporate_scenario_full_completion(client, employee_auth):
    token, headers = employee_auth
    scenario = _get_or_seed_scenario(client, headers)
    scenario_id = scenario["id"]
    full = client.get(f"/api/corporate/scenarios/{scenario_id}", headers=headers).json()

    last = None
    for q in full["questions"]:
        for letter in ["A", "B", "C", "D"]:
            resp = client.post(
                f"/api/corporate/scenarios/{scenario_id}/answer", headers=headers,
                json={"question_id": q["id"], "answer": letter},
            ).json()
            if resp["correct"]:
                last = resp
                break
    assert last["is_completed"] is True
    assert last["skill_score"] == 100.0


def test_trainer_can_verify_corporate_scenario(client, trainer_auth):
    token, headers = trainer_auth
    resp = client.post("/api/corporate/scenarios", headers=headers, json={
        "title": "Verify Test Scenario", "domain": "HR", "description": "test",
        "learning_objectives": [], "scenario": "test",
        "decision_points": [], "questions": [{
            "question_text": "Q", "options": ["A) x", "B) y"], "correct_answer": "A",
            "explanation": "e", "concept": "c",
        }],
    })
    scenario_id = resp.json()["id"]
    verify_resp = client.post(
        f"/api/corporate/scenarios/{scenario_id}/verify", headers=headers,
        json={"decision": "verify", "feedback": "Approved"},
    )
    assert verify_resp.status_code == 200
    assert verify_resp.json()["verification_status"] == "VERIFIED"


def test_employee_cannot_verify_scenario(client, employee_auth):
    token, headers = employee_auth
    scenario = _get_or_seed_scenario(client, headers)
    resp = client.post(
        f"/api/corporate/scenarios/{scenario['id']}/verify", headers=headers,
        json={"decision": "verify"},
    )
    assert resp.status_code == 403
