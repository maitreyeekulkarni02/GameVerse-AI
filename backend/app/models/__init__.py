"""
Import all models here so that Base.metadata is aware of every table
when init_db() calls Base.metadata.create_all().
"""
from app.models.user import User, UserRole  # noqa: F401
from app.models.game import Game, GameStatus, VerificationStatus  # noqa: F401
from app.models.chapter import Chapter, GameplayType  # noqa: F401
from app.models.question import Question  # noqa: F401
from app.models.progress import Progress, QuestionAttempt  # noqa: F401
from app.models.achievement import Achievement, UserAchievement  # noqa: F401
from app.models.verification import Verification  # noqa: F401
from app.models.doubt import Doubt, DoubtStatus  # noqa: F401
from app.models.leaderboard import LeaderboardSnapshot  # noqa: F401
from app.models.video import Video, VideoStatus  # noqa: F401
from app.models.corporate import CorporateScenario, CorporateProgress, CorporateDomain  # noqa: F401
from app.models.learning_event import LearningEvent  # noqa: F401

