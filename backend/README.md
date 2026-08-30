# GameVerse AI — Backend

GameVerse AI is an AI-powered, verified gamified learning ecosystem. A learner
enters a single prompt (e.g. **"Teach me Machine Learning"**) and GameVerse
generates a complete learning adventure: a story-style explainer video
specification, a cinematic story preview, chapters with checkpoint questions,
XP/mastery/confidence progression, world events, and a final challenge.

This backend is **local-first**: it runs completely offline, with zero
external API keys, using a deterministic content engine (`DemoContentProvider`)
that produces high-quality, hand-authored adventures for several topics plus
a generic template for any other topic. It also supports teacher/trainer
verification, a corporate scenario-based training module, a doubt/mentor
system, achievements, and a leaderboard.

**Also see:**
- `FRONTEND_INTEGRATION.md` — the exact API/Phaser contract for the frontend
- `BACKEND_STATUS.md` — endpoint count, test results, module summary, limitations

---

## Windows Setup Instructions

These steps assume **Windows 10/11** with **PowerShell** or **Command Prompt**.

### Requirements

- **Python 3.11 or later** (developed and tested with Python 3.12).
  Download from https://www.python.org/downloads/windows/ and make sure
  **"Add python.exe to PATH"** is checked during install.
- Verify your install:
  ```powershell
  python --version
  ```

### 1. Create a virtual environment

Open PowerShell (or Command Prompt) in the `backend` folder:

```powershell
cd backend
python -m venv venv
```

Activate it:

```powershell
# PowerShell
venv\Scripts\Activate.ps1

# Command Prompt (cmd.exe)
venv\Scripts\activate.bat
```

> If PowerShell blocks the activation script with an execution-policy
> error, run this once (as the current user, no admin needed) and retry:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```

You should see `(venv)` appear at the start of your prompt.

### 2. Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure `.env`

```powershell
copy .env.example .env
```

The defaults work out of the box in full DEMO MODE (no external services
required, no API keys needed). Key variables:

| Variable | Default | Notes |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./data/gameverse.db` | SQLite by default |
| `JWT_SECRET_KEY` | placeholder | **Change this** for any non-local deployment |
| `AI_PROVIDER` | `demo` | Set to `ai` + provide `AI_API_KEY` to use an external AI provider (optional, not required) |
| `VIDEO_PROVIDER` | `demo` | Optional external video rendering provider (not required) |
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:3000` | CORS origins for the frontend |

### 4. Initialize the database

The database is also auto-created on first server start, but you can
initialize it explicitly (recommended the first time, so you see it
succeed before starting the server):

```powershell
python -c "from app.core.database import init_db; init_db()"
```

This creates `data\gameverse.db` (a fresh, empty SQLite database) and all
required tables. The `data\` folder is created automatically if missing.

### 5. Seed demo data

Seeds 5 demo users, 5 demo educational adventures, 1 corporate scenario
(Banking Fraud Detection), the full achievement catalog, and sample doubts:

```powershell
python -m app.seed.seed_data
```

Expected output ends with `Seed complete.` This step is idempotent — running
it again will not create duplicate users/games.

### 6. Start the FastAPI server

```powershell
python run.py
```

or directly with uvicorn:

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at **http://localhost:8000**.

### 7. Open the interactive API docs

Open a browser to:
- **http://localhost:8000/docs** (Swagger UI — try endpoints directly)
- **http://localhost:8000/redoc** (ReDoc — clean reference view)

### 8. Run the test suite

With the virtual environment still active, in a **second** terminal window
(leave the server running in the first, or stop it first — tests use their
own isolated temporary SQLite database, so either is fine):

```powershell
cd backend
venv\Scripts\Activate.ps1
pytest tests/ -v
```

All **82 tests** should pass, covering registration, login, JWT auth, role
authorization, game generation, story preview, video generation, chapter
locking, correct/wrong answers, XP, mastery, confidence, level-up, world
events, final challenge, leaderboard, achievements, teacher verification,
compatibility score, doubt submission/answering, AI mentor fallback, and the
full corporate scenario flow.

### Resetting the database (Windows)

To start over with a completely fresh database:

```powershell
del data\gameverse.db
python -c "from app.core.database import init_db; init_db()"
python -m app.seed.seed_data
```

---

## macOS / Linux Setup (equivalent commands)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -c "from app.core.database import init_db; init_db()"
python -m app.seed.seed_data
python run.py
pytest tests/ -v
```

---

## Demo credentials

All demo accounts share the password: **`GameVerse@2026`**

| Role | Email |
|---|---|
| Student | `student@gameverse.demo` |
| Teacher | `teacher@gameverse.demo` |
| Trainer | `trainer@gameverse.demo` |
| Corporate Employee | `employee@gameverse.demo` |
| Admin | `admin@gameverse.demo` |

---

## The critical demo flow

```
REGISTER/LOGIN
  -> STUDENT DASHBOARD                 GET  /api/dashboard/student
  -> ENTER "Teach me Machine Learning"
  -> GENERATE ADVENTURE                POST /api/games/generate
  -> STORY VIDEO SPECIFICATION         (included in generate response / GET /api/games/{id}/video)
  -> STORY PREVIEW                     (included in generate response)
  -> CHAPTER 1                         GET  /api/games/{id}/chapters/{chapter_id}
  -> QUESTION -> ANSWER                POST /api/games/{id}/chapters/{chapter_id}/answer
  -> XP, MASTERY, CONFIDENCE, WORLD EVENT, CHAPTER 2 UNLOCK, STORY CONTINUES
  -> ... repeat through chapter 5 ...
  -> FINAL CHALLENGE                   GET  /api/games/{id}/final-challenge
  -> GAME COMPLETED, BONUS XP, LEVEL UP, LEADERBOARD UPDATE
                                        POST /api/games/{id}/final-challenge/answer
```

Teacher verification:

```
TEACHER LOGIN -> GET /api/teachers/games?status_filter=PENDING
  -> REVIEW: GET /api/teachers/games/{game_id}
  -> VERIFY: POST /api/games/{game_id}/verify  (compatibility_score, feedback)
  -> "VERIFIED LEARNING EXPERIENCE" badge on the game
```

Doubts:

```
STUDENT -> POST /api/doubts
TEACHER -> GET /api/teachers/doubts?open_only=true
TEACHER -> POST /api/doubts/{doubt_id}/answer
```

Corporate:

```
EMPLOYEE LOGIN -> GET /api/corporate/scenarios ("Banking Fraud Detection")
  -> POST /api/corporate/scenarios/{id}/answer (per decision-point question)
  -> skill score calculated
  -> TRAINER: POST /api/corporate/scenarios/{id}/verify
```

For the exact request/response JSON of every endpoint above, see
**`FRONTEND_INTEGRATION.md`**.

---

## Architecture notes

- **Local-first, zero mandatory external dependencies.** `AI_PROVIDER=demo`
  and `VIDEO_PROVIDER=demo` (the defaults) mean the entire system — content
  generation, video specs, and the AI mentor — runs on deterministic,
  rules-based logic with no network calls and no API keys.
- **Optional AI / video providers.** If `AI_PROVIDER=ai` and `AI_API_KEY` is
  set, `AIContentProvider` becomes the active provider (see
  `app/providers/ai_content_provider.py`); it is a documented integration
  point that currently defers to the demo provider, since no external key is
  available in this environment. The same pattern applies to a real video
  rendering provider.
- **Deterministic adaptive learning.** No ML infrastructure — `quiz_service.py`
  tracks per-concept failure counts and surfaces `weak_concepts` /
  `easier_retry_available` using simple, explainable thresholds.
- **Deterministic XP/leveling.** `xp_service.py` uses a clean triangular XP
  curve (`250 * (n-1) * n` cumulative XP to reach level `n`), so leveling is
  fully predictable and testable.
- **Duplicate XP prevention.** Every question attempt is recorded in
  `QuestionAttempt`; XP is only awarded once per question, the first time it
  is answered correctly.
- **Clean layering.** Routers only orchestrate HTTP concerns; all business
  logic (XP, mastery, achievements, verification, corporate scoring, etc.)
  lives in `app/services/`. Database models (`app/models/`) are fully
  decoupled from API schemas (`app/schemas/`).

## Known limitations

See `BACKEND_STATUS.md` for the current, canonical list of limitations.
