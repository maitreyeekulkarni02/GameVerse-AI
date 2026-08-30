# GameVerse AI — Backend Status

## Endpoint Count
**45 endpoints**, verified directly against the running server's
`/openapi.json` (not counted from the design spec — this is the actual
live count).

Breakdown by area:
- Health/root: 2 (`GET /`, `GET /health`)
- Authentication: 3 (`register`, `login`, `me`)
- Users: 2 (`GET /api/users/me`, `PATCH /api/users/me`)
- Games/Generation/Chapters/Answers: 10
- Videos: 3
- Progress: 4
- Leaderboard: 2
- Achievements: 1
- Verification (via games router): 2 (`verify`, `reject`)
- Doubts & Mentor: 4
- Teachers: 3
- Corporate: 7
- Analytics: 3
- Dashboards: 3

## Test Results
**54/54 tests passing** (`pytest tests/ -v`), covering:
`test_auth.py`, `test_generation.py`, `test_progress.py`, `test_quiz.py`,
`test_leaderboard.py`, `test_verification.py`, `test_doubts.py`,
`test_corporate.py`. Run against an isolated temp SQLite database
(`tests/conftest.py`), independent of the demo/dev database.

## Demo Users
All share the password **`GameVerse@2026`**:

| Role | Email |
|---|---|
| Student | `student@gameverse.demo` |
| Teacher | `teacher@gameverse.demo` |
| Trainer | `trainer@gameverse.demo` |
| Corporate Employee | `employee@gameverse.demo` |
| Admin | `admin@gameverse.demo` |

## Supported Educational Topics (Demo Content Provider)

Curated, hand-authored, deterministic 5-chapter adventures exist for:

| Topic | Adventure Title | Chapters |
|---|---|---|
| Photosynthesis | The Lost Forest | Sun Crystal → Green Guardian → Carbon Valley → Water Cavern → Ecosystem Core |
| Machine Learning | Neural Nexus | Data Vault → Feature Factory → Training Grounds → Prediction District → Overfitting Fortress |
| Cybersecurity | Cyber City | Phishing Alley → Password Fortress → MFA Station → Malware Lab → Security Command Center |
| Data Structures | The Archive of Structures | Array Hallway → Stack Tower → Queue Canal → Linked List Bridge → Tree & Graph Summit |
| Probability | The Chance Chronicles | Coin Flip Caverns → Dice Den → Independent Islands → Conditional Corridor → Distribution Observatory |

Any other prompt (e.g. "Teach me Quantum Chemistry") is handled by a
generic 5-chapter template that still produces a complete, structured
adventure with real generated questions per concept — no topic is ever
rejected.

## Corporate Scenario

**Banking Fraud Detection** (domain: `BANKING`) — pre-seeded and
pre-verified. An employee investigates suspicious transactions across 4
decision-point questions covering: unusual transaction patterns, identity
verification, risk indicators, and appropriate escalation. Skill score is
calculated as `(correct_count / total_questions) * 100`.

## Major Backend Modules

- **Core**: `config.py` (env/settings), `database.py` (SQLAlchemy/SQLite),
  `security.py` (JWT + bcrypt), `deps.py` (auth + role-guard dependencies)
- **Models** (11 files): User, Game, Chapter, Question, Progress +
  QuestionAttempt, Achievement + UserAchievement, Verification, Doubt,
  LeaderboardSnapshot, Video, CorporateScenario + CorporateProgress
- **Providers**: `DemoContentProvider` (the deterministic adventure
  engine), `AIContentProvider` (documented optional integration point,
  currently defers to demo), `DemoVideoProvider` (scene-by-scene video
  spec generator, no external video API)
- **Services** (12 files): `xp_service` (deterministic leveling curve),
  `achievement_service` (9 achievements, real trigger conditions),
  `leaderboard_service` (rank + movement tracking),
  `quiz_service` (the core answer/XP/mastery/confidence/unlock/world-event
  engine), `game_generation_service` (orchestrates provider → DB → video →
  compatibility score), `verification_service`, `doubt_service` (incl.
  deterministic AI mentor), `corporate_service` (incl. Banking Fraud demo
  builder), plus `auth_service`, `progress_service`, `video_generation_service`,
  `story_service`
- **Routers** (14 files): one per functional area, each documented with
  FastAPI `summary`/`description` so `/docs` is fully self-explanatory

## Known Limitations

- **SQLite for MVP.** Swapping `DATABASE_URL` to a Postgres connection
  string is sufficient to move to a server-grade database; SQLAlchemy
  abstracts the rest.
- **AI/video providers are documented stubs.** `AIContentProvider` and the
  real video-rendering path are real integration points (see
  `app/providers/ai_content_provider.py` and `app/providers/video_provider.py`)
  but intentionally defer to the deterministic demo engine — no external
  API key is wired in, by design (the product must run fully offline by
  default).
- **Corporate decision points are narrative metadata.** `decision_points`
  describe the scenario's structure for the frontend to render, but
  scoring only grades the attached multiple-choice `questions`, not
  free-form branching decisions.
- **Achievement checks are synchronous**, run on every answer submission.
  Simple and correct at MVP scale; would move to async/batched checks at
  much higher traffic.
- **No refresh-token endpoint.** Tokens are valid for
  `ACCESS_TOKEN_EXPIRE_MINUTES` (default 24h); the frontend should
  re-prompt login on `401`.
- **One question per chapter** in the current curated + generic content
  (the schema supports multiple; the content generators currently produce
  one checkpoint question per chapter, plus 2 questions in every final
  challenge).

## Frontend Integration Notes

See **`FRONTEND_INTEGRATION.md`** for the complete, field-by-field API and
Phaser event contract. Quick pointers:

- Base URL: `http://localhost:8000` (configure CORS via `ALLOWED_ORIGINS`
  in `.env` for your dev server's origin, e.g. `http://localhost:5173`)
- Auth: JWT Bearer token from `/api/auth/login` or `/api/auth/register`
- The single most important call for the core loop is
  `POST /api/games/generate` — it returns title, story preview, full video
  spec, all chapters (with checkpoint questions, answers withheld), and a
  sanitized final challenge in one response.
- Every chapter/final-challenge answer submission returns one unified
  `AnswerResponse` shape that drives XP, mastery, confidence, chapter
  unlocking, world events, and level-up UI — Phaser event names and
  payloads for consuming each field are fully specified in
  `FRONTEND_INTEGRATION.md` Section 9.
- Interactive schema always available live at `/docs` and `/openapi.json`.
