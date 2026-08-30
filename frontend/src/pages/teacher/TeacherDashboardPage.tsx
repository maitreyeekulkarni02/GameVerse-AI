import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getTeacherDashboard } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import type { TeacherDashboard } from "../../types/api";
import { LoadingScreen, ErrorState, Card, Badge, EmptyState } from "../../components/ui";

export function TeacherDashboardPage() {
  const [data, setData] = useState<TeacherDashboard | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      setData(await getTeacherDashboard());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading teacher dashboard..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="font-display text-2xl font-bold">Teacher Cockpit</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Review generated adventures and support your students.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Pending Review</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
            {data.pending_games.length}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Verified Games</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-green)]">
            {data.verified_games.length}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Total Students</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {data.student_statistics.total_students}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Open Doubts</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-violet-bright)]">
            {data.open_doubts_count}
          </div>
        </Card>
      </div>

      <section>
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-display text-lg font-semibold">Pending Games</h2>
          <Link to="/teacher/review" className="text-xs text-[var(--color-neon-cyan-bright)]">
            View all →
          </Link>
        </div>
        {data.pending_games.length === 0 ? (
          <EmptyState title="Nothing pending" description="All generated games have been reviewed." icon="✅" />
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.pending_games.slice(0, 6).map((g) => (
              <Link
                key={g.id}
                to={`/teacher/review/${g.id}`}
                className="gv-panel p-4 block transition-transform hover:-translate-y-0.5 hover:border-[var(--color-neon-cyan)]/40"
              >
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-semibold text-sm">{g.title}</h3>
                  <Badge tone="gold">Pending</Badge>
                </div>
                <p className="text-xs text-[var(--color-text-muted)]">{g.topic}</p>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Weak Concepts Across Class</h2>
        {data.weak_concepts.length === 0 ? (
          <EmptyState title="No weak concepts flagged" description="Students are doing well!" icon="📈" />
        ) : (
          <Card>
            <ul className="flex flex-col gap-2">
              {data.weak_concepts.map((w) => (
                <li key={w.concept} className="flex items-center justify-between text-sm">
                  <span className="capitalize">{w.concept}</span>
                  <Badge tone="red">{w.students_struggling} struggling</Badge>
                </li>
              ))}
            </ul>
          </Card>
        )}
      </section>
    </div>
  );
}
