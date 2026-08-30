from typing import List
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.achievement import UserAchievement
from app.models.leaderboard import LeaderboardSnapshot
from app.schemas.leaderboard import LeaderboardEntry, MyLeaderboardResponse
from app.services.xp_service import calculate_level


def _movement(prev_rank: int, new_rank: int) -> str:
    if prev_rank == 0:
        return "new"
    if new_rank < prev_rank:
        return "up"
    if new_rank > prev_rank:
        return "down"
    return "same"


def get_leaderboard(db: Session, limit: int = 50) -> List[LeaderboardEntry]:
    users = db.query(User).order_by(User.total_xp.desc()).limit(limit).all()
    entries: List[LeaderboardEntry] = []

    for idx, user in enumerate(users):
        rank = idx + 1
        snapshot = db.query(LeaderboardSnapshot).filter(LeaderboardSnapshot.user_id == user.id).first()
        prev_rank = snapshot.last_rank if snapshot else 0
        movement = _movement(prev_rank, rank)

        achievements_count = db.query(UserAchievement).filter(UserAchievement.user_id == user.id).count()
        level_info = calculate_level(user.total_xp)

        entries.append(LeaderboardEntry(
            rank=rank,
            user_id=user.id,
            name=user.name,
            avatar=user.avatar,
            level=level_info.level,
            xp=user.total_xp,
            mastery=round(user.mastery_score, 1),
            achievements_count=achievements_count,
            movement=movement,
        ))

        if snapshot:
            snapshot.last_rank = rank
        else:
            db.add(LeaderboardSnapshot(user_id=user.id, last_rank=rank))

    db.commit()
    return entries


def get_my_leaderboard_position(db: Session, user: User) -> MyLeaderboardResponse:
    all_users = db.query(User).order_by(User.total_xp.desc()).all()
    total_players = len(all_users)
    rank = next((i + 1 for i, u in enumerate(all_users) if u.id == user.id), total_players)

    snapshot = db.query(LeaderboardSnapshot).filter(LeaderboardSnapshot.user_id == user.id).first()
    prev_rank = snapshot.last_rank if snapshot else 0
    movement = _movement(prev_rank, rank)

    xp_to_next_rank = None
    if rank > 1:
        next_better = all_users[rank - 2]  # the user ranked just above
        xp_to_next_rank = max(next_better.total_xp - user.total_xp + 1, 0)

    level_info = calculate_level(user.total_xp)

    return MyLeaderboardResponse(
        rank=rank,
        total_players=total_players,
        movement=movement,
        xp=user.total_xp,
        level=level_info.level,
        xp_to_next_rank=xp_to_next_rank,
    )
