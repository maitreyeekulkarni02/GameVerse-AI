import { useEffect, useState } from "react";
import { getAchievements } from "../../api/leaderboard";
import { extractErrorMessage } from "../../api/client";
import type { Achievement } from "../../types/api";
import { LoadingScreen, ErrorState, Card } from "../../components/ui";

const iconMap: Record<string, string> = {
  map: "🗺️",
  check: "✅",
  crown: "👑",
  flame: "🔥",
  medal: "🎖️",
  compass: "🧭",
  star: "⭐",
  shield: "🛡️",
  lock: "🔒",
};

export function AchievementsPage() {
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      setAchievements(await getAchievements());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading achievements..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  const earnedCount = achievements.filter((a) => a.earned).length;

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-bold">Achievements</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          {earnedCount} / {achievements.length} unlocked
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {achievements.map((a) => (
          <Card key={a.code} className={a.earned ? "" : "opacity-50"}>
            <div className="flex items-start gap-3">
              <div className="text-3xl">{iconMap[a.icon] ?? "🏅"}</div>
              <div>
                <h3 className="font-semibold text-sm">{a.name}</h3>
                <p className="text-xs text-[var(--color-text-secondary)] mt-1 leading-relaxed">
                  {a.description}
                </p>
                <div className="text-xs text-[var(--color-neon-gold)] mt-2">
                  +{a.xp_bonus} XP
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
