"""
AIContentProvider â€” Production-grade Gemini-powered adventure generator.

Pipeline:
    user prompt
        â†’ sanitize / length-clamp
        â†’ structured Gemini prompt (topic-agnostic)
        â†’ Gemini REST call
        â†’ strip markdown fences
        â†’ json.loads
        â†’ Pydantic AIAdventure validation  (strict bounds, correct answers, etc.)
        â†’ normalize gameplay types + background tags
        â†’ return adventure dict

On any failure the provider falls back to DemoContentProvider and logs the error.
Gemini API keys are NEVER exposed to the frontend.
"""
import json
import logging
import re
from typing import Any, Dict, List, Optional

import httpx
from pydantic import BaseModel, Field, field_validator

from app.core.config import settings
from app.providers.base import BaseContentProvider
from app.providers.demo_content_provider import DemoContentProvider
from app.services.learning_event_service import get_relevant_learning_memories

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Supported values that the rest of the app knows about
# ---------------------------------------------------------------------------
VALID_GAMEPLAY_TYPES = {
    "EXPLORATION", "COLLECTION", "MEMORY", "PUZZLE",
    "DIALOGUE", "SCENARIO", "BOSS_CHALLENGE", "HOTSPOT",
}
VALID_BACKGROUNDS = {"email_mockup", "code_editor", "server_room", "comic_panel"}
DEFAULT_BACKGROUND = "comic_panel"


# ---------------------------------------------------------------------------
# Pydantic validation models â€“ strict, bounded
# ---------------------------------------------------------------------------

class AIHotspot(BaseModel):
    id: str = Field(default="hotspot", max_length=100)
    x: int = Field(ge=0, le=720)
    y: int = Field(ge=0, le=480)
    width: int = Field(gt=0, le=720)
    height: int = Field(gt=0, le=480)
    correct: bool
    feedback: str = Field(default="", max_length=500)


class AIGameplayConfig(BaseModel):
    id: str = Field(default="ch1_hotspot", max_length=100)
    title: str = Field(default="Interactive Challenge", max_length=200)
    instruction: str = Field(default="Click the correct element.", max_length=500)
    background: str = Field(default=DEFAULT_BACKGROUND)
    hotspots: List[AIHotspot] = Field(default_factory=list)
    xpReward: int = Field(default=75, ge=1, le=500)
    successMessage: Optional[str] = Field(default="Correct!", max_length=500)
    correctAnswer: Optional[str] = Field(default="B", max_length=5)
    missMessage: Optional[str] = Field(default=None, max_length=500)
    narration: Optional[str] = Field(default=None, max_length=1000)
    character: Optional[str] = Field(default=None, max_length=100)
    characterMood: Optional[str] = Field(default=None, max_length=50)
    environment: Optional[str] = Field(default=None, max_length=100)
    objective: Optional[str] = Field(default=None, max_length=500)

    @field_validator("hotspots")
    @classmethod
    def validate_hotspots(cls, hotspots: List[AIHotspot]) -> List[AIHotspot]:
        if hotspots and not any(h.correct for h in hotspots):
            raise ValueError("At least one hotspot must be marked correct=true")
        return hotspots


class AIQuestion(BaseModel):
    question_text: str = Field(max_length=1000)
    options: List[str] = Field(min_length=2, max_length=6)
    correct_answer: str = Field(max_length=5)
    explanation: str = Field(default="", max_length=1000)
    hint: str = Field(default="", max_length=500)
    difficulty: str = Field(default="beginner", max_length=50)
    concept: str = Field(default="", max_length=200)
    xp_reward: int = Field(default=50, ge=1, le=500)

    @field_validator("correct_answer")
    @classmethod
    def validate_correct_answer(cls, v: str) -> str:
        v = v.strip().upper()
        if not re.match(r"^[A-F]$", v):
            raise ValueError(f"correct_answer must be A-F, got: {v!r}")
        return v


class AIChapter(BaseModel):
    chapter_number: int = Field(ge=1, le=20)
    title: str = Field(max_length=200)
    story_text: str = Field(default="", max_length=2000)
    concept: str = Field(max_length=200)
    learning_objective: str = Field(default="", max_length=500)
    mission: str = Field(default="", max_length=500)
    gameplay_type: str = Field(default="HOTSPOT", max_length=50)
    gameplay_config: Dict[str, Any] = Field(default_factory=dict)
    world_event: str = Field(default="", max_length=100)
    xp_reward: int = Field(default=100, ge=1, le=1000)
    difficulty: str = Field(default="beginner", max_length=50)
    questions: List[AIQuestion] = Field(min_length=1, max_length=5)

    @field_validator("gameplay_type")
    @classmethod
    def normalize_gameplay_type(cls, v: str) -> str:
        v_upper = v.strip().upper()
        if v_upper in VALID_GAMEPLAY_TYPES:
            return v_upper
        logger.warning("Unknown gameplay_type %r â€” normalising to HOTSPOT", v)
        return "HOTSPOT"


class AIFinalChallenge(BaseModel):
    questions: List[AIQuestion] = Field(min_length=1, max_length=10)
    passing_score: int = Field(default=70, ge=0, le=100)
    bonus_xp: int = Field(default=500, ge=0, le=5000)


class AIAdventure(BaseModel):
    title: str = Field(max_length=200)
    topic: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    world_name: str = Field(max_length=200)
    story_preview: str = Field(default="", max_length=1000)
    opening_scene: str = Field(default="", max_length=1000)
    ending_scene: str = Field(default="", max_length=1000)
    learning_objectives: List[str] = Field(min_length=1, max_length=10)
    chapters: List[AIChapter] = Field(min_length=1, max_length=10)
    final_challenge: AIFinalChallenge

    @field_validator("chapters")
    @classmethod
    def validate_chapters(cls, chapters: List[AIChapter]) -> List[AIChapter]:
        if not chapters:
            raise ValueError("Adventure must have at least one chapter")
        return chapters


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sanitize_prompt(raw: str) -> str:
    """Strip control characters, collapse whitespace, hard-cap length."""
    sanitized = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", raw)
    sanitized = re.sub(r"\s{3,}", " ", sanitized).strip()
    return sanitized[:250]


def _normalize_background(raw: str) -> str:
    b = raw.strip().lower()
    if "email" in b or "phish" in b or "mail" in b:
        return "email_mockup"
    if "code" in b or "editor" in b or "python" in b or "program" in b:
        return "code_editor"
    if "server" in b or "rack" in b or "network" in b or "infra" in b or "cloud" in b:
        return "server_room"
    return DEFAULT_BACKGROUND


def _strip_html(text: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", text, flags=re.DOTALL | re.IGNORECASE)
    return re.sub(r"<[^>]+>", "", text).strip()


def _build_prompt(topic: str, difficulty: str, domain: str, remediation_hint: str) -> str:
    return f"""You are GameVerse AI, an educational adventure game generator.

Your task: Generate a complete, topic-specific gamified learning adventure for:
  Topic: {topic}
  Difficulty: {difficulty}
  Domain: {domain}
{remediation_hint}

STRICT OUTPUT RULES:
1. Return ONLY raw JSON â€” no markdown fences (no ```json), no commentary.
2. The JSON must match the schema below exactly.
3. All text content must be educational, appropriate for learners, and specific to the topic.
4. Do NOT copy the placeholder text from the schema â€” generate REAL content about: {topic}

IMPORTANT GUIDELINES:
- Each chapter must teach a distinct, concrete concept from the topic.
- Chapter 1 MUST use "gameplay_type": "HOTSPOT" and must include a gameplay_config with at least one hotspot where "correct": true.
- Hotspot x coordinates: 0-720, y coordinates: 0-480, width/height must be positive integers.
- Checkpoint questions must unambiguously test the chapter concept.
- correct_answer must be exactly one of: "A", "B", "C", "D".
- Explanations must teach WHY the answer is correct.
- XP rewards: 50-150 for chapters, 25-150 for questions.
- background must be exactly one of: "email_mockup", "code_editor", "server_room", "comic_panel".
  Choose the one that visually fits the topic best.
- Generate EXACTLY 5 chapters and EXACTLY 2 final challenge questions.

REQUIRED JSON SCHEMA (replace ALL placeholder text with real content about {topic}):
{{
  "title": "Short gamified title about {topic}",
  "topic": "{topic}",
  "description": "One-sentence description",
  "world_name": "Fictional learning world name",
  "story_preview": "Two-sentence narrative hook",
  "opening_scene": "Opening story paragraph",
  "ending_scene": "Completion narrative paragraph",
  "learning_objectives": ["Objective 1", "Objective 2", "Objective 3"],
  "chapters": [
    {{
      "chapter_number": 1,
      "title": "Chapter 1 title about first concept of {topic}",
      "story_text": "Story narration for concept 1",
      "concept": "First core concept of {topic}",
      "learning_objective": "What learner will understand",
      "mission": "Short action phrase (e.g. Find the suspicious element)",
      "gameplay_type": "HOTSPOT",
      "gameplay_config": {{
        "id": "ch1_hotspot",
        "title": "Interactive challenge title",
        "instruction": "What should the learner click and why",
        "background": "comic_panel",
        "hotspots": [
          {{"id": "correct_element", "x": 360, "y": 300, "width": 220, "height": 40, "correct": true, "feedback": "Correct! Why this is right."}},
          {{"id": "distractor_1", "x": 120, "y": 160, "width": 200, "height": 35, "correct": false, "feedback": "Not quite. Why this is wrong."}}
        ],
        "xpReward": 75,
        "successMessage": "Great job!",
        "missMessage": "Look more carefully.",
        "narration": "Short scene narration",
        "objective": "What the learner finds"
      }},
      "world_event": "CRYSTAL_ACTIVATED",
      "xp_reward": 100,
      "difficulty": "{difficulty}",
      "questions": [
        {{
          "question_text": "Question testing concept 1",
          "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
          "correct_answer": "B",
          "explanation": "B is correct because [specific reason]",
          "hint": "Think about [hint]",
          "difficulty": "{difficulty}",
          "concept": "First core concept",
          "xp_reward": 50
        }}
      ]
    }},
    {{
      "chapter_number": 2,
      "title": "Chapter 2 title",
      "story_text": "Story for concept 2",
      "concept": "Second concept of {topic}",
      "learning_objective": "Objective 2",
      "mission": "Mission 2",
      "gameplay_type": "PUZZLE",
      "gameplay_config": {{"type": "PUZZLE", "concept": "Second concept"}},
      "world_event": "FOREST_RESTORED",
      "xp_reward": 100,
      "difficulty": "{difficulty}",
      "questions": [
        {{"question_text": "Question 2", "options": ["A) Opt", "B) Opt", "C) Opt", "D) Opt"], "correct_answer": "A", "explanation": "Explanation", "hint": "Hint", "difficulty": "{difficulty}", "concept": "Second concept", "xp_reward": 50}}
      ]
    }},
    {{
      "chapter_number": 3,
      "title": "Chapter 3 title",
      "story_text": "Story for concept 3",
      "concept": "Third concept of {topic}",
      "learning_objective": "Objective 3",
      "mission": "Mission 3",
      "gameplay_type": "MEMORY",
      "gameplay_config": {{"type": "MEMORY", "concept": "Third concept"}},
      "world_event": "RIVER_FLOWING",
      "xp_reward": 100,
      "difficulty": "{difficulty}",
      "questions": [
        {{"question_text": "Question 3", "options": ["A) Opt", "B) Opt", "C) Opt", "D) Opt"], "correct_answer": "C", "explanation": "Explanation", "hint": "Hint", "difficulty": "{difficulty}", "concept": "Third concept", "xp_reward": 50}}
      ]
    }},
    {{
      "chapter_number": 4,
      "title": "Chapter 4 title",
      "story_text": "Story for concept 4",
      "concept": "Fourth concept of {topic}",
      "learning_objective": "Objective 4",
      "mission": "Mission 4",
      "gameplay_type": "COLLECTION",
      "gameplay_config": {{"type": "COLLECTION", "concept": "Fourth concept"}},
      "world_event": "CITY_REPAIRED",
      "xp_reward": 100,
      "difficulty": "{difficulty}",
      "questions": [
        {{"question_text": "Question 4", "options": ["A) Opt", "B) Opt", "C) Opt", "D) Opt"], "correct_answer": "D", "explanation": "Explanation", "hint": "Hint", "difficulty": "{difficulty}", "concept": "Fourth concept", "xp_reward": 50}}
      ]
    }},
    {{
      "chapter_number": 5,
      "title": "Chapter 5 title",
      "story_text": "Story for concept 5",
      "concept": "Fifth concept of {topic}",
      "learning_objective": "Objective 5",
      "mission": "Mission 5",
      "gameplay_type": "BOSS_CHALLENGE",
      "gameplay_config": {{"type": "BOSS_CHALLENGE", "concept": "Fifth concept"}},
      "world_event": "PORTAL_OPENED",
      "xp_reward": 150,
      "difficulty": "{difficulty}",
      "questions": [
        {{"question_text": "Advanced question 5", "options": ["A) Opt", "B) Opt", "C) Opt", "D) Opt"], "correct_answer": "B", "explanation": "Explanation", "hint": "Hint", "difficulty": "{difficulty}", "concept": "Fifth concept", "xp_reward": 100}}
      ]
    }}
  ],
  "final_challenge": {{
    "questions": [
      {{"question_text": "Final question 1 about {topic}", "options": ["A) Opt", "B) Opt", "C) Opt", "D) Opt"], "correct_answer": "A", "explanation": "Explanation", "hint": "Hint", "difficulty": "advanced", "concept": "Core concept", "xp_reward": 125}},
      {{"question_text": "Final question 2 about {topic}", "options": ["A) Opt", "B) Opt", "C) Opt", "D) Opt"], "correct_answer": "C", "explanation": "Explanation", "hint": "Hint", "difficulty": "advanced", "concept": "Core concept", "xp_reward": 125}}
    ],
    "passing_score": 70,
    "bonus_xp": 500
  }}
}}

Remember: Generate REAL, SPECIFIC content about {topic}. Do not use placeholder text.
Output ONLY the JSON object, nothing else.
"""


# ---------------------------------------------------------------------------
# Provider class
# ---------------------------------------------------------------------------

class AIContentProvider(BaseContentProvider):
    name = "ai"

    def __init__(self) -> None:
        self._fallback = DemoContentProvider()

    def generate_adventure(
        self,
        prompt: str,
        difficulty: str,
        domain: str,
        weak_concepts: Optional[List[str]] = None,
        db_session: Optional[Any] = None,
    ) -> Dict[str, Any]:
        if not settings.ai_enabled:
            logger.info(
                "AI provider not configured (AI_PROVIDER=%s, key_set=%s). "
                "Falling back to DemoContentProvider.",
                settings.AI_PROVIDER,
                bool(settings.AI_API_KEY),
            )
            return self._fallback.generate_adventure(prompt, difficulty, domain, weak_concepts, db_session)

        topic = _sanitize_prompt(prompt)
        if not topic:
            logger.warning("Prompt sanitized to empty string â€” using fallback.")
            return self._fallback.generate_adventure(prompt, difficulty, domain, weak_concepts, db_session)

        remediation_hint = ""
        if weak_concepts:
            safe_concepts = [c[:100] for c in weak_concepts[:5]]
            remediation_hint = (
                f"\nADAPTIVE LEARNING: The learner recently struggled with: "
                f"{', '.join(safe_concepts)}. "
                "Ensure Chapter 1's hotspot and questions help remediate these weaknesses."
            )

        vector_memory_hint = ""
        if db_session:
            try:
                memories = get_relevant_learning_memories(db_session, topic, limit=3)
                if memories:
                    memory_texts = [m["text"] for m in memories if m.get("text")]
                    if memory_texts:
                        vector_memory_hint = (
                            f"\nACTIAN VECTOR DB LEARNING MEMORIES RETRIEVED:\n" +
                            "\n".join(f"- {t}" for t in memory_texts) +
                            "\nUse these past learning interactions to personalize the difficulty and challenges for this student!"
                        )
            except Exception as exc:
                logger.error("Failed to inject vector memories: %s", exc)

        prompt_text = _build_prompt(topic, difficulty, domain, remediation_hint + vector_memory_hint)

        try:
            adventure = self._call_gemini(prompt_text, topic)
            if adventure is None:
                logger.info("Gemini call returned None â€” falling back to DemoContentProvider.")
                return self._fallback.generate_adventure(prompt, difficulty, domain, weak_concepts)
            return adventure

        except Exception as exc:
            logger.error("Unexpected error in AIContentProvider: %s", exc, exc_info=True)
            return self._fallback.generate_adventure(prompt, difficulty, domain, weak_concepts)

    def _call_gemini(self, prompt_text: str, topic: str) -> Optional[Dict[str, Any]]:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-1.5-flash:generateContent?key={settings.AI_API_KEY}"
        )
        payload = {
            "contents": [{"parts": [{"text": prompt_text}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.7,
                "maxOutputTokens": 8192,
            },
            "safetySettings": [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            ],
        }

        logger.info("Calling Gemini for topic: %r (prompt length: %d chars)", topic, len(prompt_text))

        try:
            response = httpx.post(url, json=payload, timeout=45.0)
        except httpx.TimeoutException:
            logger.error("Gemini request timed out for topic: %r", topic)
            return None
        except httpx.RequestError as exc:
            logger.error("Gemini network error: %s", exc)
            return None

        if response.status_code != 200:
            logger.error(
                "Gemini API error %d for topic %r: %.500s",
                response.status_code, topic, response.text,
            )
            return None

        return self._parse_and_validate(response, topic)

    def _parse_and_validate(self, response: httpx.Response, topic: str) -> Optional[Dict[str, Any]]:
        try:
            res_data = response.json()
        except Exception:
            logger.error("Gemini response body is not valid JSON")
            return None

        try:
            raw_text = res_data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            logger.error("Unexpected Gemini response structure: %s", exc)
            return None

        # Strip markdown fences
        clean_text = raw_text.strip()
        clean_text = re.sub(r"^```(?:json)?\s*", "", clean_text, flags=re.IGNORECASE)
        clean_text = re.sub(r"\s*```$", "", clean_text).strip()

        try:
            parsed_data = json.loads(clean_text)
        except json.JSONDecodeError as exc:
            logger.error("Failed to JSON-parse Gemini output for %r: %s", topic, exc)
            return None

        if not isinstance(parsed_data, dict):
            logger.error("Gemini output is not a JSON object for topic %r", topic)
            return None

        try:
            validated = AIAdventure.model_validate(parsed_data)
        except Exception as exc:
            logger.error("Pydantic validation failed for topic %r: %s", topic, exc)
            return None

        adventure = validated.model_dump()
        self._normalize_adventure(adventure)
        logger.info("Successfully generated and validated adventure for topic: %r", topic)
        return adventure

    @staticmethod
    def _normalize_adventure(adventure: Dict[str, Any]) -> None:
        chapters = adventure.get("chapters", [])
        if not chapters:
            return

        # Chapter 1 â†’ force HOTSPOT
        ch1 = chapters[0]
        ch1["gameplay_type"] = "HOTSPOT"
        cfg = ch1.get("gameplay_config", {})
        if not isinstance(cfg, dict):
            cfg = {}
            ch1["gameplay_config"] = cfg

        # Ensure at least one correct hotspot in ch1
        hotspots = cfg.get("hotspots", [])
        if not isinstance(hotspots, list) or not hotspots or not any(
            (h.get("correct") if isinstance(h, dict) else False) for h in hotspots
        ):
            cfg["hotspots"] = [
                {
                    "id": "correct_element",
                    "x": 360,
                    "y": 240,
                    "width": 200,
                    "height": 60,
                    "correct": True,
                    "feedback": "Correct! You identified the key element.",
                }
            ]

        # Normalize background
        cfg["background"] = _normalize_background(str(cfg.get("background", "")))

        # Strip HTML from all text fields
        for ch in chapters:
            ch["title"] = _strip_html(str(ch.get("title", "")))
            ch["story_text"] = _strip_html(str(ch.get("story_text", "")))
            ch["mission"] = _strip_html(str(ch.get("mission", "")))
            for q in ch.get("questions", []):
                q["question_text"] = _strip_html(str(q.get("question_text", "")))
                q["explanation"] = _strip_html(str(q.get("explanation", "")))
                q["hint"] = _strip_html(str(q.get("hint", "")))
                if isinstance(q.get("options"), list):
                    q["options"] = [_strip_html(str(o)) for o in q["options"]]

        fc = adventure.get("final_challenge", {})
        for q in fc.get("questions", []):
            q["question_text"] = _strip_html(str(q.get("question_text", "")))
            q["explanation"] = _strip_html(str(q.get("explanation", "")))

