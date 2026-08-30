# GameVerse AI — Frontend

React + Vite + TypeScript + Tailwind CSS + Phaser frontend for GameVerse AI,
built from scratch against the GameVerse AI FastAPI backend's documented
contract (see `../backend/FRONTEND_INTEGRATION.md`).

## Stack

- React 19 + TypeScript
- Vite 8 (dev server + build)
- Tailwind CSS v4 (via `@tailwindcss/vite`)
- React Router v6 (routing, role-based protected routes)
- Axios (centralized API client with auth interceptor)
- Phaser 3 (real interactive gameplay engine — world map, 7 minigame types,
  checkpoint bridge to React, victory scene)

## Prerequisites

- **Node.js 20+** and npm (developed/tested on Node 22)
- The GameVerse AI backend running locally (see `../backend/README.md`) —
  the frontend expects it at `http://localhost:8000` by default

## Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open **http://localhost:5173**.

`.env` controls the backend base URL:

```
VITE_API_BASE_URL=http://localhost:8000
```

## Available scripts

```bash
npm run dev      # start the Vite dev server (hot reload)
npm run build    # type-check (tsc -b) + production build to dist/
npm run lint     # oxlint
npm run preview  # preview the production build locally
```

## Project structure

```
src/
├── api/            # Centralized API service layer, one module per backend area
│   ├── client.ts        # axios instance, auth token handling, 401 interceptor
│   ├── auth.ts, games.ts, videos.ts, progress.ts, leaderboard.ts,
│   ├── verification.ts, doubts.ts, corporate.ts, dashboard.ts, users.ts
├── components/
│   ├── ui/               # Button, Card, Badge, ProgressBar, Spinner, Empty/ErrorState
│   ├── layout/            # Navbar, AppShell, per-role tabbed layouts
│   ├── student/           # CheckpointModal, FinalChallengeFlow, StoryIntro
├── context/          # AuthContext (session/JWT), ToastContext (notifications)
├── game/
│   ├── core/              # eventBus.ts (React<->Phaser typed events), PhaserCanvas.tsx
│   └── scenes/             # BootScene, WorldMapScene, ChapterPlayScene, VictoryScene
├── pages/
│   ├── public/             # Landing, About, Login, Register
│   ├── student/             # Dashboard, Adventures, AdventurePage (gameplay), Leaderboard, Achievements, Doubts
│   ├── teacher/              # Dashboard, Review list/detail, Analytics, Student detail, Doubts
│   ├── trainer/               # Dashboard, Scenario list/detail, Create scenario
│   ├── corporate/              # Dashboard, Scenario list, Scenario play
│   └── admin/                   # Overview (honest about backend scope limits)
├── routes/           # ProtectedRoute (role-based route guarding)
└── types/api.ts     # TypeScript types mirroring the backend's Pydantic schemas exactly
```

## Phaser integration

Phaser is not decorative — it's the real gameplay layer. `PhaserCanvas.tsx`
mounts a single `Phaser.Game` instance; all communication between React and
Phaser flows through a typed event bus (`src/game/core/eventBus.ts`), never
through Phaser internals directly:

- **WorldMapScene** renders the chapter path (locked/unlocked/completed nodes)
- **ChapterPlayScene** runs a distinct minigame per `gameplay_type`
  (EXPLORATION, COLLECTION, MEMORY, PUZZLE, DIALOGUE, SCENARIO, BOSS_CHALLENGE)
  before handing off to a React-rendered `CheckpointModal` for the actual
  question/answer API call
- Answer results are fed back into Phaser as events (`CHECKPOINT_CORRECT`,
  `XP_UPDATE`, `WORLD_TRANSFORM`, `CHAPTER_UNLOCKED`, `GAME_COMPLETED`),
  driving in-game visual feedback and the **VictoryScene** on completion

The Phaser bundle is route-level code-split (`React.lazy`) so it's only
downloaded when a student actually enters an adventure.

## Verified status

- `npx tsc --noEmit` / `npm run build`: **0 errors**
- `npm run lint`: **0 errors** (17 stylistic warnings — data-fetch-in-`useEffect`
  pattern, intentional, no query library dependency added)
- Full integration-tested against the live backend: see
  `../scripts/integration_test.py` (41/41 checks passing)
