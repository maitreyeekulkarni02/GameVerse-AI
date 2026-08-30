# GameVerse AI — Frontend Integration Contract

This document is the **exact contract** the React/Lovable frontend and the
Phaser game layer must use to talk to the GameVerse AI backend. Every
endpoint, request shape, and response shape below was captured directly
from the running backend (`/openapi.json` and live requests), not invented.
Field names, types, and casing are exact.

For interactive, always-current documentation, the backend also serves:
- Swagger UI: `GET /docs`
- ReDoc: `GET /redoc`
- Raw OpenAPI schema: `GET /openapi.json`

---

## 1. Base API URL

```
http://localhost:8000
```

Configurable on the frontend side; the backend's CORS allow-list is set via
`ALLOWED_ORIGINS` in `.env` (defaults to `http://localhost:5173` and
`http://localhost:3000`).

All endpoint paths below are relative to the base URL and already include
the `/api` prefix where the backend uses one (health checks do not).

---

## 2. Authentication Flow

GameVerse AI uses **JWT Bearer authentication**.

### 2.1 Register

```
POST /api/auth/register
Content-Type: application/json
```

Request:
```json
{
  "name": "Ava Student",
  "email": "ava@example.com",
  "password": "SecurePass123",
  "role": "STUDENT"
}
```
`role` is one of: `STUDENT` (default if omitted), `TEACHER`, `TRAINER`, `CORPORATE_EMPLOYEE`, `ADMIN`.

Response (`201 Created`):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "2256c5cc-55ac-49cd-86d7-963a1913cfa6",
    "name": "Ava Student",
    "email": "ava@example.com",
    "role": "STUDENT",
    "avatar": "default_avatar.png",
    "total_xp": 0,
    "player_level": 1,
    "mastery_score": 0.0,
    "confidence_score": 0.0,
    "created_at": "2026-08-14T18:37:53.943780",
    "updated_at": "2026-08-14T18:37:53.943784"
  }
}
```

### 2.2 Login

```
POST /api/auth/login
Content-Type: application/json
```
Request:
```json
{ "email": "ava@example.com", "password": "SecurePass123" }
```
Response: identical shape to register's `TokenResponse` above (`200 OK`).
`401` on invalid credentials.

### 2.3 Using the token

Every other endpoint (except `/`, `/health`, `/api/auth/register`,
`/api/auth/login`) requires:

```
Authorization: Bearer <access_token>
```

Missing/invalid/expired token → `401 Unauthorized`.
Valid token but insufficient role → `403 Forbidden`.

### 2.4 Get current user

```
GET /api/auth/me
Authorization: Bearer <token>
```
Response: the same `user` object shape shown above (no wrapper).

Tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (default 1440 = 24h).
There is no refresh-token endpoint in this version — the frontend should
re-prompt login on `401`.

---

## 3. Role Permissions Summary

| Role | Can do |
|---|---|
| `STUDENT` | Generate/play games, submit doubts, use AI mentor, view own progress/dashboard/leaderboard |
| `TEACHER` | Everything a student can view for grading purposes, PLUS: verify/reject academic games, answer doubts, view teacher analytics/dashboard |
| `TRAINER` | Verify/reject corporate scenarios, create scenarios, view corporate analytics/dashboard; also included in `require_teacher_or_trainer` checks |
| `CORPORATE_EMPLOYEE` | Answer corporate scenario questions, view corporate dashboard |
| `ADMIN` | Superset of all of the above (included in every role-guard) |

A `403` response means the endpoint exists but the authenticated user's role
isn't permitted; a `401` means authentication itself failed.

---

## 4. Game Generation — the "one prompt" flow

### 4.1 Generate an adventure

```
POST /api/games/generate
Authorization: Bearer <token>
Content-Type: application/json
```
Request:
```json
{
  "prompt": "Teach me Machine Learning",
  "difficulty": "beginner",
  "domain": "education"
}
```
`difficulty` and `domain` are optional strings (defaults `"beginner"` /
`"education"`). `user_id` is also accepted but not required — the server
always trusts the authenticated user.

Response (`201 Created`) — **this is the single response that gives the
frontend everything needed to start the adventure**:

```json
{
  "game_id": "a76b104f-4e8f-403a-8db6-d103daa72e44",
  "title": "Neural Nexus",
  "topic": "Machine Learning",
  "description": "Journey through the Neural Nexus to master how machines learn from data.",
  "story_preview": "A newly-born AI has lost its ability to learn. Your mission is to guide it through the Nexus, restoring its understanding of data, features, training, and prediction.",
  "learning_objectives": [
    "Explain the role of data in machine learning",
    "Identify what a feature is",
    "Describe the training process",
    "Explain what predictions are",
    "Recognize overfitting and the importance of generalization"
  ],
  "video": { "...": "see Section 5 (Video / Story) below" },
  "chapters": [ "...", "see Section 6 (Chapters) below" ],
  "final_challenge": {
    "questions": [
      { "id": "62f0510f-...", "question_text": "...", "options": ["A) ...","B) ...","C) ...","D) ..."], "concept": "features" }
    ],
    "passing_score": 70,
    "bonus_xp": 500
  },
  "verification_status": "PENDING",
  "compatibility_score": 76.0
}
```

Note: internally, the Game model's `final_challenge.questions` also
include `correct_answer`/`explanation`/`hint`/`xp_reward`, **but both the
`generate` response and the standalone GET below strip those fields** — the
frontend never receives correct answers up front for the main game.

Supported curated topics (deterministic, hand-authored): **Photosynthesis,
Machine Learning, Cybersecurity, Data Structures, Probability**. Any other
prompt still produces a complete 5-chapter adventure via a generic template
(same structure, generated concepts based on the prompt's topic).

### 4.2 List games

```
GET /api/games?mine_only=false
Authorization: Bearer <token>
```
`mine_only` (optional bool, default `false`) filters to the current user's
own created games.

Response: array of:
```json
{
  "id": "a76b104f-...",
  "title": "Neural Nexus",
  "topic": "Machine Learning",
  "status": "GENERATED",
  "verification_status": "PENDING",
  "compatibility_score": 76.0,
  "creator_id": "2256c5cc-...",
  "created_at": "2026-08-14T18:38:08.454691"
}
```
`status` ∈ `DRAFT | GENERATED | IN_PROGRESS | COMPLETED | VERIFIED`.
`verification_status` ∈ `PENDING | VERIFIED | REJECTED`.

### 4.3 Get a single game (full detail)

```
GET /api/games/{game_id}
Authorization: Bearer <token>
```
Response:
```json
{
  "id": "a76b104f-...",
  "title": "Neural Nexus",
  "topic": "Machine Learning",
  "prompt": "Teach me Machine Learning",
  "description": "...",
  "domain": "education",
  "world_name": "Neural Nexus",
  "story_preview": "...",
  "opening_scene": "...",
  "ending_scene": "...",
  "learning_objectives": ["..."],
  "difficulty": "beginner",
  "status": "IN_PROGRESS",
  "verification_status": "PENDING",
  "compatibility_score": 76.0,
  "final_challenge": { "questions": [...], "passing_score": 70, "bonus_xp": 500 },
  "creator_id": "2256c5cc-...",
  "supervisor_id": null,
  "created_at": "2026-08-14T18:38:08.454691",
  "updated_at": "2026-08-14T18:38:16.797177"
}
```
`404` if the game doesn't exist.

---

## 5. Video / Story Structure

The video specification is generated **before gameplay can start**, and is
already embedded in the `generate` response under `"video"`. It can also be
fetched independently:

```
GET /api/games/{game_id}/video
Authorization: Bearer <token>
```

Response shape (`VideoOut`):
```json
{
  "id": "32c55398-...",
  "game_id": "a76b104f-...",
  "title": "Neural Nexus: A Story of Machine Learning",
  "duration_seconds": 64,
  "script": "[Scene 1] Welcome to Neural Nexus. ...\n\n[Scene 2] ...",
  "scenes": [
    {
      "scene_number": 1,
      "duration": 8,
      "visual_description": "A wide establishing shot of the world of 'Neural Nexus', introducing the setting and the mission ahead.",
      "narration": "Welcome to Neural Nexus. This is the story of Machine Learning, waiting to be understood.",
      "caption": "Welcome to Neural Nexus",
      "concept": "introduction",
      "transition": "fade"
    }
  ],
  "narration": "Welcome to Neural Nexus. This is the story ... (full concatenated narration)",
  "captions": ["Welcome to Neural Nexus", "The Data Vault", "..."],
  "status": "READY",
  "provider": "demo",
  "video_url": "",
  "thumbnail_url": "",
  "created_at": "2026-08-14T18:38:08.468183"
}
```

**Frontend rendering notes:**
- `status` is `READY` in demo mode (no real video file). `video_url` and
  `thumbnail_url` are empty strings in demo mode — the frontend should
  render the video as a **cinematic scene sequence** (slideshow/animated
  panels) using `scenes[]`, not as an actual `<video>` file, unless a real
  external video provider is later configured (then `video_url` would be
  populated).
- `scenes[].transition` is a hint string (`"fade" | "slide" | "zoom" |
  "dissolve" | "cut"`) for how to animate between scenes.
- There is always one intro scene (`concept: "introduction"`), one scene
  per chapter (`concept` = that chapter's concept), and one outro scene
  (`concept: "conclusion"`).
- After the video, show `story_preview` (from the game object) as the
  cinematic story preview screen, THEN allow entry into Chapter 1.

There is also a manual regeneration endpoint (not needed in the normal
flow, since `generate` already creates the video automatically):
```
POST /api/videos/generate/{game_id}
```
and a lookup-by-id endpoint:
```
GET /api/videos/{video_id}
```

---

## 6. Chapter Structure

### 6.1 List all chapters for a game

```
GET /api/games/{game_id}/chapters
Authorization: Bearer <token>
```
Response: array of `ChapterOut`:
```json
{
  "id": "f9d63173-1917-4d67-bc7c-cecfc979beab",
  "game_id": "a76b104f-4e8f-403a-8db6-d103daa72e44",
  "chapter_number": 1,
  "title": "The Data Vault",
  "story_text": "You arrive at the Data Vault, a sprawling archive of examples: images, numbers, and labels waiting to teach a machine how to think.",
  "concept": "data",
  "learning_objective": "Understand that data (examples) is the foundation every ML model learns from.",
  "mission": "Unlock the vault by proving you understand why data matters.",
  "gameplay_type": "EXPLORATION",
  "gameplay_config": { "type": "EXPLORATION", "concept": "data" },
  "world_event": "SUN_CRYSTAL_ACTIVATED",
  "xp_reward": 100,
  "difficulty": "beginner",
  "is_unlocked": true,
  "is_completed": false,
  "questions": [ { "...": "see Section 7" } ]
}
```

`gameplay_type` is one of exactly 7 values (see Section 9 for the Phaser
mapping): `EXPLORATION | COLLECTION | MEMORY | PUZZLE | DIALOGUE | SCENARIO
| BOSS_CHALLENGE`.

`world_event` is the event string this chapter fires **when completed**
(e.g. `SUN_CRYSTAL_ACTIVATED`, `FOREST_RESTORED`, `RIVER_FLOWING`,
`CITY_REPAIRED`, `PORTAL_OPENED` for the curated topics — generic-topic
adventures cycle through the same 5 codes in order).

### 6.2 Get a single chapter

```
GET /api/games/{game_id}/chapters/{chapter_id}
Authorization: Bearer <token>
```
Response: same `ChapterOut` shape as above. `404` if not found.

**Important:** only Chapter 1 starts with `is_unlocked: true`. All later
chapters are `is_unlocked: false` until the prior chapter is completed via
a correct answer (see Section 8). Attempting to answer a locked chapter's
question returns `403 Forbidden`.

---

## 7. Question / Checkpoint Structure

Within a chapter's `questions[]` array (or fetched via chapter endpoints),
each question is a `QuestionOut` — **note the correct answer is always
withheld from this payload**:

```json
{
  "id": "2386876f-11d2-422d-b046-9ebc7e134e65",
  "chapter_id": "f9d63173-1917-4d67-bc7c-cecfc979beab",
  "question_text": "What does a machine learning model primarily learn from?",
  "options": [
    "A) Pre-written rules only",
    "B) Data / examples",
    "C) Random guessing",
    "D) The internet's mood"
  ],
  "hint": "Think about what you'd need to show a computer many examples of.",
  "difficulty": "beginner",
  "concept": "data",
  "xp_reward": 100
}
```

`options` are pre-formatted strings with the letter prefix baked in
(`"A) ..."`, `"B) ..."`, etc.) — the frontend should display them as-is and
send back **just the letter** (`"A"`, `"B"`, `"C"`, or `"D"`, case-insensitive)
as the answer.

---

## 8. Answer Submission & Response

### 8.1 Submit a chapter checkpoint answer

```
POST /api/games/{game_id}/chapters/{chapter_id}/answer
Authorization: Bearer <token>
Content-Type: application/json
```
Request:
```json
{ "question_id": "2386876f-11d2-422d-b046-9ebc7e134e65", "answer": "B" }
```

Response (`AnswerResponse`) — **this single response drives every visual
reaction the frontend/Phaser needs**:

Wrong answer example:
```json
{
  "correct": false,
  "explanation": "Machine learning models learn patterns by analyzing data — examples that show input-output relationships — rather than being explicitly programmed with rules.",
  "hint": "Think about what you'd need to show a computer many examples of.",
  "xp_earned": 0,
  "mastery_change": -1.0,
  "confidence_change": -4.0,
  "chapter_completed": false,
  "next_chapter_unlocked": false,
  "world_event": null,
  "next_story": null,
  "new_player_level": 1,
  "leveled_up": false,
  "leaderboard_position": 3,
  "retry_allowed": true,
  "easier_retry_available": false
}
```

Correct answer example:
```json
{
  "correct": true,
  "explanation": "Machine learning models learn patterns by analyzing data — examples that show input-output relationships — rather than being explicitly programmed with rules.",
  "hint": null,
  "xp_earned": 100,
  "mastery_change": 8.0,
  "confidence_change": 6.0,
  "chapter_completed": true,
  "next_chapter_unlocked": true,
  "world_event": "SUN_CRYSTAL_ACTIVATED",
  "next_story": "Inside the Feature Factory, raw data is transformed into meaningful characteristics — features — that a model can actually use.",
  "new_player_level": 1,
  "leveled_up": false,
  "leaderboard_position": 3,
  "retry_allowed": false,
  "easier_retry_available": false
}
```

**Field-by-field frontend behavior:**

| Field | Type | Frontend behavior |
|---|---|---|
| `correct` | bool | Show success/fail UI state |
| `explanation` | string | Always shown after any submission |
| `hint` | string\|null | Only present (non-null) on wrong answers |
| `xp_earned` | int | Animate XP counter by this amount (0 if wrong, or if re-submitting a question already answered correctly — duplicate XP is prevented server-side) |
| `mastery_change` / `confidence_change` | float | Animate the mastery/confidence bars by this delta (can be negative on wrong answers) |
| `chapter_completed` | bool | If true, play chapter-complete celebration |
| `next_chapter_unlocked` | bool | If true, unlock/animate the next chapter node on the world map |
| `world_event` | string\|null | If non-null, trigger the named Phaser world transformation (see Section 9.8) |
| `next_story` | string\|null | If non-null, show as the next story beat / transition text |
| `new_player_level` | int | Current level after this answer (reflects any level-up, including from achievement bonus XP) |
| `leveled_up` | bool | If true, play a level-up celebration using `new_player_level` |
| `leaderboard_position` | int | Current global rank after this answer — can update a live rank widget |
| `retry_allowed` | bool | `true` when wrong (frontend should let the student try again); `false` once answered correctly |
| `easier_retry_available` | bool | `true` after 2+ failures on the same concept — frontend can offer a simplified hint/retry path (deterministic adaptive learning, no ML) |

`403` if the chapter is locked. `404` if the question isn't in that chapter.

### 8.2 Final Challenge

```
GET /api/games/{game_id}/final-challenge
Authorization: Bearer <token>
```
Response:
```json
{
  "game_id": "a76b104f-...",
  "questions": [
    {
      "id": "62f0510f-...",
      "question_text": "Which best describes 'features' in a machine learning model?",
      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "concept": "features",
      "difficulty": "advanced"
    }
  ],
  "passing_score": 70,
  "bonus_xp": 500
}
```

```
POST /api/games/{game_id}/final-challenge/answer
Authorization: Bearer <token>
Content-Type: application/json
```
Request: `{ "question_id": "62f0510f-...", "answer": "B" }`

Response: the **same `AnswerResponse` shape** as chapter answers. Notable
differences in practice:
- `chapter_completed` / `next_chapter_unlocked` are always `false` here.
- Once **all** final-challenge questions have been answered correctly, the
  game transitions to `status: "COMPLETED"`, bonus XP (`bonus_xp` from the
  final-challenge object, default 500) is added on top of the per-question
  `xp_reward`, and the response's `world_event` becomes `"TOPIC_MASTERED"`
  with `next_story` set to the game's `ending_scene`.

`403` if any regular chapter is still incomplete — the frontend must gate
the "Final Challenge" UI behind all chapters showing `is_completed: true`.

---

## 9. Phaser Integration — exact consumption guide

Phaser does not talk to the backend directly for game logic — **React
fetches from the REST API and passes structured data into Phaser scenes as
config objects.** Phaser never needs its own auth or fetch calls; all XP/
mastery/answer-correctness logic lives server-side.

### 9.1 Consuming the generated game
On `POST /api/games/generate` success, pass the response into Phaser as the
"world config":
```js
phaserGame.scene.start('WorldScene', {
  gameId: response.game_id,
  worldName: response.title,        // use as the overworld map name
  topic: response.topic,
  storyPreview: response.story_preview,
  chapters: response.chapters,      // full ordered chapter list, see 9.3
});
```

### 9.2 World configuration
There is no separate "world" endpoint — the world is implicitly defined by
the ordered `chapters[]` array from `generate` (or `GET
/api/games/{id}/chapters`). Build the overworld map by iterating
`chapters` in `chapter_number` order and placing one node per chapter:
```js
chapters.forEach(ch => {
  worldMap.addNode({
    id: ch.id,
    order: ch.chapter_number,
    title: ch.title,
    locked: !ch.is_unlocked,
    completed: ch.is_completed,
    gameplayType: ch.gameplay_type,   // drives which minigame scene loads
  });
});
```

### 9.3 Chapter configuration
Each chapter object maps directly to a Phaser scene launch config:
```js
phaserGame.scene.start('ChapterScene', {
  chapterId: chapter.id,
  chapterNumber: chapter.chapter_number,
  title: chapter.title,
  storyText: chapter.story_text,       // show as an intro dialogue/cutscene
  mission: chapter.mission,            // show as the objective/quest text
  concept: chapter.concept,
  gameplayType: chapter.gameplay_type, // see 9.4 mapping
  gameplayConfig: chapter.gameplay_config, // { type, concept } — extend server-side if a gameplay type needs richer config later
  xpReward: chapter.xp_reward,
});
```

### 9.4 Gameplay type → Phaser scene mapping
`gameplay_type` is one of 7 fixed values. The backend does not prescribe
implementation, only the semantic type — suggested Phaser scene mapping:

| `gameplay_type` | Suggested Phaser minigame |
|---|---|
| `EXPLORATION` | Free-roam map exploration scene leading to the checkpoint |
| `COLLECTION` | Collect-the-items scene (e.g. gather scattered objects) |
| `MEMORY` | Memory/matching minigame |
| `PUZZLE` | Puzzle-solving scene (sliding pieces, sequencing, etc.) |
| `DIALOGUE` | NPC dialogue-tree scene |
| `SCENARIO` | Branching-scenario / decision scene |
| `BOSS_CHALLENGE` | Boss-battle style climactic encounter (always the 5th/last chapter) |

Regardless of minigame type, every chapter always ends by presenting its
**checkpoint question** (Section 9.5) — the minigame is a wrapper/warm-up
around the same underlying question-answer contract.

### 9.5 Question checkpoint
When the chapter's minigame completes (or immediately, if the frontend
wants a simpler flow), show the checkpoint using `chapter.questions[0]`
(current adventures use exactly one question per chapter):
```js
phaserGame.events.emit('SHOW_CHECKPOINT', {
  questionId: question.id,
  text: question.question_text,
  options: question.options,   // render as 4 tappable buttons, A-D
  hint: question.hint,         // available to show if the player struggles
});
```
When the player selects an option, extract just the letter (`"A"`-`"D"`)
and call the answer endpoint (Section 8.1) from React, then feed the
response back into Phaser as events (next subsections).

### 9.6 Correct answer event
On `AnswerResponse.correct === true`, emit into Phaser:
```js
phaserGame.events.emit('CHECKPOINT_CORRECT', {
  explanation: resp.explanation,
  xpEarned: resp.xp_earned,
  masteryChange: resp.mastery_change,
  confidenceChange: resp.confidence_change,
});
```
Play a success animation/sound, then chain into 9.7–9.9 as applicable.

On `correct === false`, emit `CHECKPOINT_INCORRECT` with `explanation`,
`hint`, and `easier_retry_available`, and re-open the checkpoint for retry
(`retry_allowed` will be `true`).

### 9.7 XP event
Always emit after any answer (correct or not), using the same response:
```js
phaserGame.events.emit('XP_UPDATE', {
  xpEarned: resp.xp_earned,               // 0 on wrong or duplicate-correct
  newPlayerLevel: resp.new_player_level,
  leveledUp: resp.leveled_up,
});
```
If `leveledUp` is true, play a level-up sequence keyed off `newPlayerLevel`.

### 9.8 World transformation event
Only emit when `resp.world_event` is non-null:
```js
if (resp.world_event) {
  phaserGame.events.emit('WORLD_TRANSFORM', { code: resp.world_event });
}
```
Known codes emitted by the curated adventures: `SUN_CRYSTAL_ACTIVATED`,
`FOREST_RESTORED`, `RIVER_FLOWING`, `CITY_REPAIRED`, `PORTAL_OPENED`, and
`TOPIC_MASTERED` (final-challenge completion only). Generic-topic
adventures reuse these same 5 chapter-level codes in order. Map each code
to a specific world-map visual change (e.g. `FOREST_RESTORED` → turn the
gray forest tiles green). New/unrecognized codes should be handled
gracefully (no-op or generic "something changed" effect) since future
topics could introduce new event names.

### 9.9 Chapter unlock event
Only emit when `resp.next_chapter_unlocked === true`:
```js
if (resp.next_chapter_unlocked) {
  phaserGame.events.emit('CHAPTER_UNLOCKED', { nextStory: resp.next_story });
}
```
This is the cue to animate the next node on the world map becoming
accessible, and optionally show `next_story` as a transition/cutscene
before returning to the world map.

### 9.10 Final challenge
Fetch via `GET /api/games/{id}/final-challenge` once every chapter shows
`is_completed: true`. Present all of its `questions[]` (same option/letter
contract as regular checkpoints) as a climactic multi-question sequence.
Submit each via `POST /api/games/{id}/final-challenge/answer` individually
— there is no "submit all at once" endpoint. Use the same
`CHECKPOINT_CORRECT` / `CHECKPOINT_INCORRECT` / `XP_UPDATE` events per
question.

### 9.11 Game completion
After the **last** final-challenge question is answered correctly, that
response will have `world_event: "TOPIC_MASTERED"` and `next_story` set to
the ending scene. Use this exact signal (not a separate "completion"
endpoint) to trigger the finale:
```js
if (resp.world_event === 'TOPIC_MASTERED') {
  phaserGame.events.emit('GAME_COMPLETED', {
    bonusXpIncluded: true,       // resp.xp_earned already includes the bonus_xp
    endingScene: resp.next_story,
    finalLevel: resp.new_player_level,
    leveledUp: resp.leveled_up,
    leaderboardPosition: resp.leaderboard_position,
  });
}
```
Afterward, `GET /api/games/{id}` will show `status: "COMPLETED"`. The
frontend can then route to a summary/results screen and optionally poll
`GET /api/achievements` to show any newly-earned badges.

---

## 10. XP / Level-Up Structure (standalone)

```
GET /api/progress/level
Authorization: Bearer <token>
```
Response (`LevelInfo`):
```json
{
  "level": 1,
  "current_xp": 275,
  "xp_for_next_level": 500,
  "progress_percentage": 55.0
}
```
Useful for rendering a persistent XP bar outside of any specific game
screen. The leveling curve is a deterministic triangular curve
(`250 * (n-1) * n` cumulative XP to reach level `n`): Level 2 = 500 XP,
Level 3 = 1500 XP, Level 4 = 3000 XP, Level 5 = 5000 XP, etc.

---

## 11. Leaderboard Structure

```
GET /api/leaderboard
Authorization: Bearer <token>
```
Response: array of entries directly (no wrapper object):
```json
[
  {
    "rank": 1,
    "user_id": "81804b54-...",
    "name": "Prof. Ananya Rao",
    "avatar": "default_avatar.png",
    "level": 3,
    "xp": 2600,
    "mastery": 0.0,
    "achievements_count": 0,
    "movement": "new"
  }
]
```
`movement` ∈ `"up" | "down" | "same" | "new"` (relative to the last time
the leaderboard was fetched — comparing against a server-side rank
snapshot).

```
GET /api/leaderboard/me
Authorization: Bearer <token>
```
Response (`MyLeaderboardResponse`):
```json
{
  "rank": 3,
  "total_players": 5,
  "movement": "new",
  "xp": 275,
  "level": 1,
  "xp_to_next_rank": 926
}
```
`xp_to_next_rank` is `null` if already rank 1.

---

## 12. Verification Structure

```
POST /api/games/{game_id}/verify
POST /api/games/{game_id}/reject
Authorization: Bearer <token>   (TEACHER, TRAINER, or ADMIN only)
Content-Type: application/json
```
Request (both endpoints accept the same body; `decision` should logically
match the endpoint used, but the field itself governs behavior):
```json
{ "decision": "verify", "feedback": "Great pacing and clear checkpoints.", "compatibility_score": 93 }
```
`decision` ∈ `"verify" | "reject"`. `compatibility_score` is optional
(0-100); if provided, it overwrites the auto-calculated score.

Response (`VerificationOut`):
```json
{
  "id": "28f7f17b-...",
  "game_id": "a76b104f-...",
  "verifier_id": "fb51f7b3-...",
  "verifier_name": "Dr. Aarav Mehta",
  "decision": "VERIFIED",
  "feedback": "Great pacing and clear checkpoints.",
  "compatibility_score": 93.0,
  "created_at": "2026-08-14T18:38:34.819189",
  "updated_at": "2026-08-14T18:38:34.844944"
}
```
On success, the underlying game's `verification_status` becomes `VERIFIED`
(or `REJECTED`) and `status` becomes `VERIFIED` — the frontend should show
a **"✓ VERIFIED LEARNING EXPERIENCE"** badge when
`game.verification_status === "VERIFIED"`.

Teacher review endpoints:
```
GET /api/teachers/games?status_filter=PENDING
GET /api/teachers/games/{game_id}
```
(`status_filter` optional query param, matches `VerificationStatus` values.)

---

## 13. Doubt Structure

```
POST /api/doubts
Authorization: Bearer <token>
Content-Type: application/json
```
Request:
```json
{ "game_id": "a76b104f-...", "chapter_id": null, "question_id": null, "message": "Why is data important?" }
```
All of `game_id`, `chapter_id`, `question_id` are optional/nullable.

Response (`201 Created`, `DoubtOut`):
```json
{
  "id": "24a9d287-...",
  "student_id": "2256c5cc-...",
  "game_id": "a76b104f-...",
  "chapter_id": null,
  "question_id": null,
  "message": "Why is data important?",
  "status": "OPEN",
  "answer": "",
  "answered_by": null,
  "answered_at": null,
  "created_at": "2026-08-14T18:38:34.400312"
}
```
`status` ∈ `"OPEN" | "ANSWERED"`.

```
GET /api/doubts/me                              (student's own doubts)
GET /api/teachers/doubts?open_only=true          (TEACHER/TRAINER/ADMIN)
POST /api/doubts/{doubt_id}/answer               (TEACHER/TRAINER/ADMIN)
```
Answer request: `{ "answer": "..." }` → returns the same `DoubtOut` shape
with `status: "ANSWERED"`, `answer` filled in, `answered_by` set, and
`answered_at` timestamped.

---

## 14. Mentor Structure (AI Mentor, deterministic — no external API)

```
POST /api/mentor/explain
Authorization: Bearer <token>
Content-Type: application/json
```
Request:
```json
{ "game_id": "a76b104f-...", "chapter_id": null, "question_id": null, "message": "Explain please" }
```
Response (`MentorExplainResponse`):
```json
{
  "explanation": "This adventure, 'Neural Nexus', is all about mastering Machine Learning. Journey through the Neural Nexus to master how machines learn from data. Try revisiting the story preview if you'd like a refresher: A newly-born AI has lost its ability to learn. ... (Question asked: \"Explain please\")",
  "related_concept": "Machine Learning",
  "source": "deterministic_mentor"
}
```
`source` is always `"deterministic_mentor"` in the current build (no
external AI key is used) — the frontend can use this to label the response
as "GameVerse Mentor" rather than implying a specific third-party AI brand.

---

## 15. Corporate Scenario Structure

```
GET /api/corporate/scenarios
Authorization: Bearer <token>
```
Response: array of `CorporateScenarioOut`:
```json
{
  "id": "7092847c-...",
  "title": "Banking Fraud Detection",
  "domain": "BANKING",
  "description": "An interactive scenario where you investigate suspicious transactions as part of a bank's fraud-monitoring team.",
  "learning_objectives": ["Recognize unusual transaction patterns", "..."],
  "scenario": "You are a fraud-monitoring analyst at a regional bank. ...",
  "decision_points": [
    { "title": "Transaction Pattern Review", "description": "Assess account activity for structuring." }
  ],
  "questions": [
    {
      "id": "5819bc85-...",
      "question_text": "A customer's account shows five withdrawals of $9,900 each within one hour...",
      "options": ["A) Normal spending behavior", "B) Possible structuring to avoid reporting thresholds", "C) A currency conversion error", "D) A loyalty program bonus"],
      "correct_answer": "B",
      "explanation": "Multiple transactions just under a reporting threshold is a classic red flag...",
      "concept": "unusual transaction patterns"
    }
  ],
  "skill_assessment": { "passing_score": 70, "max_score": 100 },
  "trainer_id": "81804b54-...",
  "verification_status": "VERIFIED",
  "created_at": "2026-08-14T18:37:55.107562"
}
```
**Note:** unlike game/chapter questions, corporate `questions[]` DOES
include `correct_answer` and `explanation` directly in the GET response
(no separate answer-hiding layer is applied for this module) — treat these
as answer-key metadata and avoid rendering `correct_answer` to the
employee in the UI even though it's present in the payload.

`domain` ∈ `BANKING | CYBERSECURITY | COMPLIANCE | HR | SALES |
CUSTOMER_SERVICE`.

```
POST /api/corporate/scenarios/{scenario_id}/answer
Authorization: Bearer <token>   (CORPORATE_EMPLOYEE, TRAINER, or ADMIN)
Content-Type: application/json
```
Request: `{ "question_id": "5819bc85-...", "answer": "B" }`

Response (`CorporateAnswerResponse`):
```json
{
  "correct": true,
  "explanation": "Multiple transactions just under a reporting threshold is a classic red flag for 'structuring'...",
  "skill_score": 25.0,
  "correct_count": 1,
  "total_questions": 4,
  "is_completed": false
}
```
`skill_score` is `(correct_count / total_questions) * 100`, updated after
every submission. Like chapter questions, a question can be retried until
answered correctly (no penalty for retrying a wrong answer, but a
question already answered correctly is locked and won't be re-scored).
`is_completed` becomes `true` once every question in the scenario has been
answered correctly.

Trainer verification: `POST /api/corporate/scenarios/{scenario_id}/verify`
with `{ "decision": "verify" | "reject", "feedback": "..." }` — mirrors the
academic verification flow, setting `verification_status` on the scenario.

Other corporate endpoints: `POST /api/corporate/scenarios` (trainer create),
`GET /api/corporate/scenarios/{id}`, `GET
/api/corporate/employees/{employee_id}/progress`, `GET
/api/corporate/analytics`.

---

## 16. Progress / Analytics Structures

### 16.1 Per-game progress
```
GET /api/progress/games/{game_id}
Authorization: Bearer <token>
```
Response (`ProgressOut`):
```json
{
  "id": "3da9cb81-...",
  "user_id": "2256c5cc-...",
  "game_id": "a76b104f-...",
  "topic": "Machine Learning",
  "current_chapter_number": 2,
  "completed_chapters": ["f9d63173-..."],
  "unlocked_chapters": ["f9d63173-...", "16360de6-..."],
  "correct_answers": 1,
  "incorrect_answers": 1,
  "attempt_count": 2,
  "weak_concepts": [],
  "mastered_concepts": ["data"],
  "xp_earned": 100,
  "mastery": 8.0,
  "confidence": 6.0,
  "world_events": ["SUN_CRYSTAL_ACTIVATED"],
  "is_completed": false,
  "time_spent_seconds": 0,
  "last_played": "2026-08-14T18:38:16.797177"
}
```
Also available: `GET /api/progress/me` (all games), `GET
/api/progress/topics/{topic}` (progress records for a topic name).

### 16.2 Student dashboard (aggregated, single call)
```
GET /api/dashboard/student
Authorization: Bearer <token>
```
Response:
```json
{
  "profile": { "...": "UserOut shape, see Section 2.1" },
  "level": { "level": 1, "current_xp": 275, "xp_for_next_level": 500, "progress_percentage": 55.0 },
  "recent_games": [
    { "game_id": "...", "title": "Neural Nexus", "topic": "Machine Learning", "mastery": 8.0, "confidence": 6.0, "is_completed": false, "last_played": "..." }
  ],
  "active_games": [
    { "game_id": "...", "topic": "Machine Learning", "current_chapter_number": 2 }
  ],
  "mastery": 1.33,
  "confidence": 1.0,
  "achievements": [
    { "code": "FIRST_ADVENTURE", "earned_at": "2026-08-14T18:38:16.744364" }
  ],
  "leaderboard_rank": { "rank": 3, "total_players": 5, "movement": "new", "xp": 275, "level": 1, "xp_to_next_rank": 926 }
}
```
This is the recommended single call to populate a student's home screen.

### 16.3 Achievements catalog
```
GET /api/achievements
Authorization: Bearer <token>
```
Response: array of every achievement in the catalog, each annotated with
whether the current user has earned it:
```json
[
  {
    "code": "FIRST_ADVENTURE",
    "name": "First Adventure",
    "description": "Started your very first GameVerse adventure.",
    "icon": "map",
    "xp_bonus": 50,
    "earned": true,
    "earned_at": "2026-08-14T18:38:16.744364"
  }
]
```
9 achievements total: `FIRST_ADVENTURE`, `FIRST_CORRECT_ANSWER`,
`TOPIC_MASTER`, `STREAK_STARTER`, `QUIZ_MASTER`, `GAME_EXPLORER`,
`LEVEL_UP`, `KNOWLEDGE_GUARDIAN`, `CYBER_DEFENDER`. `icon` is a semantic
string (`"map"`, `"check"`, `"crown"`, etc.) for the frontend to map to an
actual icon asset — no image URLs are returned.

### 16.4 Teacher dashboard / analytics
```
GET /api/dashboard/teacher            (TEACHER/TRAINER/ADMIN)
GET /api/analytics/class              (TEACHER/TRAINER/ADMIN)
GET /api/analytics/games/{game_id}    (TEACHER/TRAINER/ADMIN)
GET /api/analytics/students/{student_id}  (TEACHER/TRAINER/ADMIN)
```
`analytics/class` response shape (fields are exactly the router's literal
dict — see `app/routers/analytics.py` as the source of truth):
```json
{
  "total_students": 1,
  "average_score": 0.0,
  "average_mastery": 0.0,
  "average_confidence": 0.0,
  "completion_rate": 0.0,
  "quiz_accuracy": 0.0,
  "weak_concepts": [{ "concept": "overfitting/generalization", "students_struggling": 2 }],
  "students_needing_help": [{ "student_id": "...", "name": "...", "mastery_score": 0.0, "confidence_score": 0.0 }],
  "engagement": [{ "student_id": "...", "name": "...", "games_played": 5 }]
}
```

### 16.5 Corporate dashboard
```
GET /api/dashboard/corporate   (CORPORATE_EMPLOYEE sees own progress; TRAINER/ADMIN see team-wide stats)
```
Employee view:
```json
{
  "assigned_scenarios": [{ "scenario_id": "...", "title": "Banking Fraud Detection", "domain": "BANKING", "verification_status": "VERIFIED" }],
  "skill_scores": [{ "scenario_id": "...", "skill_score": 100.0, "is_completed": true }],
  "completion": { "completed": 1, "total_attempted": 1 }
}
```
Trainer/admin view swaps `skill_scores`/`completion` for
`team_statistics` and `trainer_verification` — see `app/routers/dashboard.py`
for the exact literal shape if building a trainer-facing screen.

---

## 17. Error Response Shape

All errors follow FastAPI's standard shape:
```json
{ "detail": "Human-readable message" }
```
Common status codes used throughout: `400` (bad request, e.g. duplicate
email), `401` (missing/invalid auth), `403` (role not permitted / chapter
locked), `404` (resource not found).

---

## 18. Summary Checklist for Frontend Implementation

1. Register/login → store `access_token`, attach as `Authorization: Bearer`.
2. `POST /api/games/generate` with a single prompt → receive title, story
   preview, video spec, all 5 chapters (chapter 1 unlocked), final
   challenge (sanitized).
3. Show video scenes → show story preview → enter Chapter 1.
4. Render chapter's `mission`/`story_text` → run the Phaser minigame keyed
   by `gameplay_type` → show the checkpoint question → submit answer.
5. React to `AnswerResponse` fields to drive XP bar, mastery/confidence
   bars, world-map transformation, chapter unlock, and story continuation.
6. Repeat through chapter 5 → fetch and complete the final challenge →
   detect `world_event === "TOPIC_MASTERED"` for the completion sequence.
7. Poll `/api/leaderboard`, `/api/achievements`, and `/api/dashboard/student`
   as needed to keep peripheral UI (rank, badges, home screen) in sync.
