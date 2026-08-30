"""
GameVerse AI Backend - FastAPI application entrypoint.

Local-first, works fully offline in DEMO MODE with zero external API keys.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.routers import (
    auth, users, games, generation, videos, progress, leaderboard,
    achievements, verification, doubts, teachers, corporate, analytics, dashboard,
)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "GameVerse AI is an AI-powered, verified gamified learning ecosystem. "
        "Enter a single prompt (e.g. 'Teach me Machine Learning') and receive a "
        "complete adventure: story-style explainer video, story preview, chapters "
        "with checkpoint questions, XP/mastery/confidence progression, world events, "
        "and a final challenge. Runs fully offline in DEMO MODE -- no external AI "
        "API key required."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
from fastapi.staticfiles import StaticFiles

audio_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/audio"))
os.makedirs(audio_dir, exist_ok=True)
app.mount("/api/audio", StaticFiles(directory=audio_dir), name="audio")



@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/", tags=["Health"], summary="Health check")
def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "ok",
        "mode": "demo" if not settings.ai_enabled else "ai",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"], summary="Health check")
def health():
    return {"status": "healthy"}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(games.router)
app.include_router(generation.router)
app.include_router(videos.router)
app.include_router(progress.router)
app.include_router(leaderboard.router)
app.include_router(achievements.router)
app.include_router(verification.router)
app.include_router(doubts.router)
app.include_router(teachers.router)
app.include_router(corporate.router)
app.include_router(analytics.router)
app.include_router(dashboard.router)
