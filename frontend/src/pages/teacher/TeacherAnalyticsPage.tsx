import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getClassAnalytics } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import type { ClassAnalytics } from "../../types/api";
import { LoadingScreen, ErrorState, Card, Badge, EmptyState } from "../../components/ui";

export function TeacherAnalyticsPage() {
  const [data, setData] = useState<ClassAnalytics | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      setData(await getClassAnalytics());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading analytics..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-bold">Class Analytics</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Aggregate performance across all students.
        </p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Students</div>
          <div className="text-2xl font-display font-bold">{data.total_students}</div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Avg. Mastery</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {data.average_mastery.toFixed(1)}%
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Quiz Accuracy</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-green)]">
            {data.quiz_accuracy.toFixed(1)}%
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Completion Rate</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
            {data.completion_rate.toFixed(1)}%
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section>
          <h2 className="font-display text-lg font-semibold mb-3">Students Needing Help</h2>
          {data.students_needing_help.length === 0 ? (
            <EmptyState title="Everyone's doing great" icon="🎉" />
          ) : (
            <div className="flex flex-col gap-2">
              {data.students_needing_help.map((s) => (
                <Link key={s.student_id} to={`/teacher/students/${s.student_id}`}>
                  <Card className="transition-colors hover:border-[var(--color-neon-cyan)]/40">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium">{s.name}</span>
                      <div className="flex gap-2">
                        <Badge tone="red">Mastery {s.mastery_score.toFixed(0)}%</Badge>
                      </div>
                    </div>
                  </Card>
                </Link>
              ))}
            </div>
          )}
        </section>

        <section>
          <h2 className="font-display text-lg font-semibold mb-3">Weak Concepts</h2>
          {data.weak_concepts.length === 0 ? (
            <EmptyState title="No weak concepts" icon="📈" />
          ) : (
            <Card>
              <ul className="flex flex-col gap-2">
                {data.weak_concepts.map((w) => (
                  <li key={w.concept} className="flex items-center justify-between text-sm">
                    <span className="capitalize">{w.concept}</span>
                    <Badge tone="red">{w.students_struggling}</Badge>
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </section>
      </div>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Engagement</h2>
        <Card>
          <div className="flex flex-col gap-2">
            {data.engagement.map((e) => (
              <Link
                key={e.student_id}
                to={`/teacher/students/${e.student_id}`}
                className="flex items-center justify-between text-sm border-b border-[var(--color-border-subtle)] last:border-0 py-1.5 hover:text-[var(--color-neon-cyan-bright)] transition-colors"
              >
                <span>{e.name}</span>
                <span className="text-[var(--color-text-muted)]">{e.games_played} games played</span>
              </Link>
            ))}
          </div>
        </Card>
      </section>
    </div>
  );
}
