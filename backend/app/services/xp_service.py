"""
Deterministic XP and player-level calculation.

Level progression uses an increasing XP curve:
    XP required to REACH level N (from level 1) = 100 * (N-1) * N / 2 * scaling

For simplicity and predictability we use a clean triangular curve:
    total_xp_for_level(n) = 250 * (n - 1) * n  // cumulative XP needed to reach level n
This gives:
    Level 1 -> 0 XP
    Level 2 -> 500 XP
    Level 3 -> 1500 XP
    Level 4 -> 3000 XP
    Level 5 -> 5000 XP
    ...
"""
from app.schemas.progress import LevelInfo

BASE_XP_PER_LEVEL = 250


def _cumulative_xp_for_level(level: int) -> int:
    """Total XP required to REACH the given level (level 1 = 0 XP)."""
    if level <= 1:
        return 0
    return BASE_XP_PER_LEVEL * (level - 1) * level


def calculate_level(total_xp: int) -> LevelInfo:
    """Given a total XP amount, compute the player's current level and progress."""
    level = 1
    while _cumulative_xp_for_level(level + 1) <= total_xp:
        level += 1
        if level > 999:  # safety guard
            break

    xp_at_current_level = _cumulative_xp_for_level(level)
    xp_at_next_level = _cumulative_xp_for_level(level + 1)
    current_xp_in_level = total_xp - xp_at_current_level
    xp_needed_for_next = xp_at_next_level - xp_at_current_level

    progress_percentage = 0.0
    if xp_needed_for_next > 0:
        progress_percentage = round((current_xp_in_level / xp_needed_for_next) * 100, 2)

    return LevelInfo(
        level=level,
        current_xp=total_xp,
        xp_for_next_level=xp_at_next_level,
        progress_percentage=min(progress_percentage, 100.0),
    )


def would_level_up(old_total_xp: int, new_total_xp: int) -> bool:
    return calculate_level(old_total_xp).level < calculate_level(new_total_xp).level
