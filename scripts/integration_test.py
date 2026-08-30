import requests, sys, json

BASE = "http://localhost:8000"
FRONTEND_ORIGIN = "http://localhost:5173"
results = []

def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append((name, status, detail))
    print(f"[{status}] {name} {detail}")

s = requests.Session()
s.headers.update({"Origin": FRONTEND_ORIGIN, "Content-Type": "application/json"})

# 1. Register a fresh student (as the frontend Register page would)
import uuid
email = f"itest_{uuid.uuid4().hex[:6]}@test.demo"
r = s.post(f"{BASE}/api/auth/register", json={"name":"Integration Tester","email":email,"password":"TestPass123","role":"STUDENT"})
check("Register", r.status_code == 201, f"status={r.status_code}")
token = r.json()["access_token"]
s.headers.update({"Authorization": f"Bearer {token}"})

# 2. /api/auth/me (session restore simulation)
r = s.get(f"{BASE}/api/auth/me")
check("Auth /me", r.status_code == 200 and r.json()["email"] == email)

# 3. Student dashboard
r = s.get(f"{BASE}/api/dashboard/student")
check("Student dashboard", r.status_code == 200, f"keys={list(r.json().keys())}")

# 4. Generate adventure (the core one-prompt flow)
r = s.post(f"{BASE}/api/games/generate", json={"prompt":"Teach me Machine Learning","difficulty":"beginner","domain":"education"})
check("Generate adventure", r.status_code == 201)
game = r.json()
game_id = game["game_id"]
check("  - has video", bool(game.get("video")))
check("  - has chapters", len(game.get("chapters", [])) == 5)
check("  - chapter 1 unlocked", game["chapters"][0]["is_unlocked"] is True)

# 5. Fetch chapters (AdventurePage load)
r = s.get(f"{BASE}/api/games/{game_id}/chapters")
check("List chapters", r.status_code == 200)
chapters = r.json()

# 6. Fetch video
r = s.get(f"{BASE}/api/games/{game_id}/video")
check("Get video", r.status_code == 200 and r.json()["status"] == "READY")

# 7. Answer chapter 1 (wrong then correct - matches CheckpointModal flow)
ch1 = chapters[0]
q1 = ch1["questions"][0]
r = s.post(f"{BASE}/api/games/{game_id}/chapters/{ch1['id']}/answer", json={"question_id": q1["id"], "answer": "Z"})
check("Wrong answer handled", r.status_code == 200 and r.json()["correct"] is False)

correct_letter = None
for letter in ["A","B","C","D"]:
    r = s.post(f"{BASE}/api/games/{game_id}/chapters/{ch1['id']}/answer", json={"question_id": q1["id"], "answer": letter})
    if r.json()["correct"]:
        correct_letter = letter
        break
check("Correct answer awards XP", correct_letter is not None and r.json()["xp_earned"] > 0)
check("Chapter completed + next unlocked", r.json()["chapter_completed"] and r.json()["next_chapter_unlocked"])

# 8. Refetch chapters (as handleCheckpointDone does)
r = s.get(f"{BASE}/api/games/{game_id}/chapters")
chapters = r.json()
check("Chapter 2 now unlocked", chapters[1]["is_unlocked"] is True)

# 9. Doubt submission
r = s.post(f"{BASE}/api/doubts", json={"game_id": game_id, "message": "Why does data matter?"})
check("Submit doubt", r.status_code == 201)

# 10. Mentor
r = s.post(f"{BASE}/api/mentor/explain", json={"game_id": game_id, "message": "explain please"})
check("Ask mentor", r.status_code == 200 and r.json()["source"] == "deterministic_mentor")

# 11. Leaderboard
r = s.get(f"{BASE}/api/leaderboard")
check("Leaderboard", r.status_code == 200 and isinstance(r.json().get("entries"), list))
r = s.get(f"{BASE}/api/leaderboard/me")
check("My leaderboard position", r.status_code == 200)

# 12. Achievements
r = s.get(f"{BASE}/api/achievements")
check("Achievements list", r.status_code == 200 and any(a["earned"] for a in r.json()))

print("\n=== TEACHER FLOW ===")
t = requests.Session()
t.headers.update({"Origin": FRONTEND_ORIGIN, "Content-Type": "application/json"})
r = t.post(f"{BASE}/api/auth/login", json={"email":"teacher@gameverse.demo","password":"GameVerse@2026"})
check("Teacher login", r.status_code == 200)
t.headers.update({"Authorization": f"Bearer {r.json()['access_token']}"})

r = t.get(f"{BASE}/api/dashboard/teacher")
check("Teacher dashboard", r.status_code == 200)

r = t.get(f"{BASE}/api/teachers/games?status_filter=PENDING")
check("Teacher review list", r.status_code == 200)

r = t.post(f"{BASE}/api/games/{game_id}/verify", json={"decision":"verify","feedback":"Great!","compatibility_score":90})
check("Teacher verify game", r.status_code == 200 and r.json()["decision"] == "VERIFIED")

r = t.get(f"{BASE}/api/analytics/class")
check("Class analytics", r.status_code == 200)

r = t.get(f"{BASE}/api/teachers/doubts?open_only=true")
check("Teacher doubts list", r.status_code == 200)

print("\n=== TRAINER FLOW ===")
tr = requests.Session()
tr.headers.update({"Origin": FRONTEND_ORIGIN, "Content-Type": "application/json"})
r = tr.post(f"{BASE}/api/auth/login", json={"email":"trainer@gameverse.demo","password":"GameVerse@2026"})
check("Trainer login", r.status_code == 200)
tr.headers.update({"Authorization": f"Bearer {r.json()['access_token']}"})

r = tr.get(f"{BASE}/api/dashboard/corporate")
check("Trainer dashboard (corporate)", r.status_code == 200 and "team_statistics" in r.json())

r = tr.get(f"{BASE}/api/corporate/scenarios")
check("List scenarios", r.status_code == 200)
scenario_id = r.json()[0]["id"]

r = tr.post(f"{BASE}/api/corporate/scenarios", json={
    "title": "Integration Test Scenario", "domain": "HR", "description": "test",
    "learning_objectives": [], "scenario": "test scenario",
    "decision_points": [], "questions": [{
        "question_text": "Q?", "options": ["A) a","B) b"], "correct_answer":"A",
        "explanation":"e", "concept":"c"
    }]
})
check("Trainer create scenario", r.status_code == 201)
new_scenario_id = r.json()["id"]

r = tr.post(f"{BASE}/api/corporate/scenarios/{new_scenario_id}/verify", json={"decision":"verify","feedback":"ok"})
check("Trainer verify scenario", r.status_code == 200)

print("\n=== CORPORATE FLOW ===")
c = requests.Session()
c.headers.update({"Origin": FRONTEND_ORIGIN, "Content-Type": "application/json"})
r = c.post(f"{BASE}/api/auth/login", json={"email":"employee@gameverse.demo","password":"GameVerse@2026"})
check("Employee login", r.status_code == 200)
c.headers.update({"Authorization": f"Bearer {r.json()['access_token']}"})

r = c.get(f"{BASE}/api/dashboard/corporate")
check("Employee dashboard", r.status_code == 200 and "skill_scores" in r.json())

r = c.get(f"{BASE}/api/corporate/scenarios/{scenario_id}")
check("Get scenario detail", r.status_code == 200)
questions = r.json()["questions"]
q = questions[0]
for letter in ["A","B","C","D"]:
    r = c.post(f"{BASE}/api/corporate/scenarios/{scenario_id}/answer", json={"question_id": q["id"], "answer": letter})
    if r.json()["correct"]:
        break
check("Employee answer scenario question", r.json()["correct"] is True)

print("\n=== ROLE SECURITY ===")
r = s.get(f"{BASE}/api/analytics/class")
check("Student blocked from teacher analytics (403)", r.status_code == 403)
r = c.get(f"{BASE}/api/teachers/games")
check("Employee blocked from teacher controls (403)", r.status_code == 403)
r = s.post(f"{BASE}/api/games/{game_id}/verify", json={"decision":"verify"})
check("Student blocked from verify (403)", r.status_code == 403)
r = requests.get(f"{BASE}/api/auth/me")
check("No token rejected (401)", r.status_code == 401)

print("\n=== SUMMARY ===")
failed = [x for x in results if x[1] == "FAIL"]
print(f"Total: {len(results)}  Passed: {len(results)-len(failed)}  Failed: {len(failed)}")
if failed:
    print("FAILURES:")
    for name, status, detail in failed:
        print(f"  - {name}: {detail}")
    sys.exit(1)
else:
    print("ALL INTEGRATION CHECKS PASSED")

print("\n=== PHASE 9 ADDITIONS ===")
# Profile update
r = s.get(f"{BASE}/api/users/me")
check("Get my user (users.ts)", r.status_code == 200)
r = s.patch(f"{BASE}/api/users/me", json={"name": "Updated Name"})
check("Update my profile", r.status_code == 200 and r.json()["name"] == "Updated Name")

# Teacher student detail analytics
r = s.get(f"{BASE}/api/dashboard/student")
student_id = r.json()["profile"]["id"]
r = t.get(f"{BASE}/api/analytics/students/{student_id}")
check("Teacher: student analytics detail", r.status_code == 200 and r.json()["student_id"] == student_id)

# Teacher game analytics
r = t.get(f"{BASE}/api/analytics/games/{game_id}")
check("Teacher: game analytics detail", r.status_code == 200)
