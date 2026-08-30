import { useEffect, useState } from "react";
import { getLeaderboard, getMyLeaderboardPosition } from "../../api/leaderboard";
import { extractErrorMessage } from "../../api/client";
import type { LeaderboardEntry, MyLeaderboardPosition } from "../../types/api";
import { LoadingScreen, ErrorState, Badge } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";

const movementIcon: Record<string, string> = {
  up: "▲",
  down: "▼",
  same: "•",
  new: "✦",
};

export function LeaderboardPage() {
  const { user } = useAuth();
  const [entries, setEntries] = useState<LeaderboardEntry[]>([]);
  const [myPosition, setMyPosition] = useState<MyLeaderboardPosition | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const [lb, mine] = await Promise.all([getLeaderboard(), getMyLeaderboardPosition()]);
      setEntries(lb);
      setMyPosition(mine);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading leaderboard..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="flex flex-col gap-6 max-w-3xl mx-auto">
      <div>
        <h1 className="font-display text-2xl font-bold">Leaderboard</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          See how you rank against every learner on GameVerse AI.
        </p>
      </div>

      {myPosition && (
        <div className="gv-panel gv-panel-glow p-5 flex items-center justify-between">
          <div>
            <div className="text-xs text-[var(--color-text-muted)]">Your Rank</div>
            <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
              #{myPosition.rank}
              <span className="text-sm text-[var(--color-text-muted)] font-normal">
                {" "}
                / {myPosition.total_players}
              </span>
            </div>
          </div>
          {myPosition.xp_to_next_rank !== null && (
            <div className="text-right text-xs text-[var(--color-text-secondary)]">
              {myPosition.xp_to_next_rank} XP to next rank
            </div>
          )}
        </div>
      )}

      <div className="gv-panel overflow-hidden">
        {entries.map((entry, i) => (
          <div
            key={entry.user_id}
            className={`flex items-center gap-4 px-5 py-3.5 ${
              i !== entries.length - 1 ? "border-b border-[var(--color-border-subtle)]" : ""
            } ${entry.user_id === user?.id ? "bg-[var(--color-neon-violet)]/5" : ""}`}
          >
            <div className="w-8 text-center font-display font-bold text-[var(--color-text-secondary)]">
              {entry.rank <= 3 ? ["🥇", "🥈", "🥉"][entry.rank - 1] : entry.rank}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium truncate">{entry.name}</div>
              <div className="text-xs text-[var(--color-text-muted)]">Level {entry.level}</div>
            </div>
            <Badge tone="gold">{entry.xp} XP</Badge>
            <span className="text-xs text-[var(--color-text-muted)] w-6 text-center">
              {movementIcon[entry.movement]}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
