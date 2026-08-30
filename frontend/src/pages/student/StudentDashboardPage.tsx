import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getStudentDashboard } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import type { StudentDashboard } from "../../types/api";
import { LoadingScreen, ErrorState, EmptyState, Card, Badge } from "../../components/ui";
import { XpLevelWidget } from "../../components/dashboard/XpLevelWidget";

export function StudentDashboardPage() {
  const [data, setData] = useState<StudentDashboard | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const dashboard = await getStudentDashboard();
      setData(dashboard);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading your dashboard..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold">
            Welcome back, {data.profile.name.split(" ")[0]}
          </h1>
          <p className="text-sm text-[var(--color-text-secondary)]">
            Ready to continue your learning adventure?
          </p>
        </div>
        <Link to="/student/adventures/new" className="gv-btn-primary px-5 py-2.5 rounded-xl text-sm whitespace-nowrap">
          + New Adventure
        </Link>
      </div>

      {/* Top stats row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <XpLevelWidget level={data.level} />
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Mastery</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {data.mastery.toFixed(1)}%
          </div>
          <div className="text-xs text-[var(--color-text-secondary)] mt-1">
            Confidence: {data.confidence.toFixed(1)}%
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Leaderboard Rank</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
            #{data.leaderboard_rank.rank}
            <span className="text-sm text-[var(--color-text-muted)] font-normal">
              {" "}
              / {data.leaderboard_rank.total_players}
            </span>
          </div>
          <div className="text-xs text-[var(--color-text-secondary)] mt-1 capitalize">
            {data.leaderboard_rank.movement === "new" ? "Just joined" : data.leaderboard_rank.movement}
          </div>
        </Card>
      </div>

      {/* Active adventures */}
      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Continue Playing</h2>
        {data.active_games.length === 0 ? (
          <EmptyState
            title="No active adventures"
            description="Start a new adventure to begin your learning journey."
            action={
              <Link to="/student/adventures/new" className="gv-btn-primary px-5 py-2 rounded-lg text-sm">
                Generate an Adventure
              </Link>
            }
            icon="🗺️"
          />
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.active_games.map((g) => (
              <Link
                key={g.game_id}
                to={`/student/adventures/${g.game_id}`}
                className="gv-panel p-5 block transition-transform hover:-translate-y-0.5 hover:border-[var(--color-neon-violet)]/40"
              >
                <h3 className="font-semibold mb-1">{g.topic}</h3>
                <p className="text-xs text-[var(--color-text-secondary)]">
                  Chapter {g.current_chapter_number} in progress
                </p>
              </Link>
            ))}
          </div>
        )}
      </section>

      {/* Recent games + achievements */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <section className="lg:col-span-2">
          <h2 className="font-display text-lg font-semibold mb-3">Recent Adventures</h2>
          {data.recent_games.length === 0 ? (
            <EmptyState title="No adventures yet" description="Your played adventures will appear here." icon="📖" />
          ) : (
            <div className="flex flex-col gap-3">
              {data.recent_games.map((g) => (
                <Link
                  key={g.game_id}
                  to={`/student/adventures/${g.game_id}`}
                  className="gv-panel p-4 flex items-center justify-between transition-colors hover:border-[var(--color-neon-violet)]/40"
                >
                  <div>
                    <div className="font-medium text-sm">{g.title}</div>
                    <div className="text-xs text-[var(--color-text-muted)]">{g.topic}</div>
                  </div>
                  <div className="flex items-center gap-3">
                    {g.is_completed && <Badge tone="green">Completed</Badge>}
                    <span className="text-xs text-[var(--color-text-secondary)]">
                      {g.mastery.toFixed(0)}% mastery
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </section>

        <section>
          <h2 className="font-display text-lg font-semibold mb-3">Achievements</h2>
          <Card>
            {data.achievements.length === 0 ? (
              <p className="text-sm text-[var(--color-text-secondary)]">
                No achievements earned yet — start playing to unlock them!
              </p>
            ) : (
              <ul className="flex flex-col gap-2">
                {data.achievements.slice(0, 5).map((a) => (
                  <li key={a.code} className="flex items-center gap-2 text-sm">
                    <span className="text-lg">🏅</span>
                    <span className="text-[var(--color-text-secondary)]">
                      {a.code.replace(/_/g, " ")}
                    </span>
                  </li>
                ))}
              </ul>
            )}
            <Link
              to="/student/achievements"
              className="text-xs text-[var(--color-neon-violet-bright)] mt-3 inline-block"
            >
              View all achievements →
            </Link>
          </Card>
        </section>
      </div>
    </div>
  );
}
