import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { getStudentAnalytics } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import { LoadingScreen, ErrorState, Card, Badge } from "../../components/ui";

interface StudentAnalyticsShape {
  student_id: string;
  name: string;
  total_xp: number;
  player_level: number;
  mastery_score: number;
  confidence_score: number;
  games_played: number;
  games_completed: number;
  quiz_accuracy: number;
  weak_concepts: { concept: string; students_struggling: number }[];
  per_game_progress: {
    game_id: string;
    topic: string;
    mastery: number;
    confidence: number;
    is_completed: boolean;
  }[];
}

export function TeacherStudentDetailPage() {
  const { studentId } = useParams<{ studentId: string }>();
  const [data, setData] = useState<StudentAnalyticsShape | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    if (!studentId) return;
    setIsLoading(true);
    setError(null);
    try {
      const res = (await getStudentAnalytics(studentId)) as StudentAnalyticsShape;
      setData(res);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studentId]);

  if (isLoading) return <LoadingScreen message="Loading student analytics..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-6">
      <div>
        <Link to="/teacher/analytics" className="text-xs text-[var(--color-text-muted)]">
          ← Back to class analytics
        </Link>
        <h1 className="font-display text-2xl font-bold mt-1">{data.name}</h1>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Level</div>
          <div className="text-2xl font-display font-bold">{data.player_level}</div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Total XP</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
            {data.total_xp}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Mastery</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {data.mastery_score.toFixed(0)}%
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Quiz Accuracy</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-green)]">
            {data.quiz_accuracy.toFixed(0)}%
          </div>
        </Card>
      </div>

      <Card>
        <div className="flex justify-between text-sm mb-1">
          <span className="text-[var(--color-text-secondary)]">Games Completed</span>
          <span>{data.games_completed} / {data.games_played}</span>
        </div>
      </Card>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Weak Concepts</h2>
        {data.weak_concepts.length === 0 ? (
          <Card>
            <p className="text-sm text-[var(--color-text-secondary)]">No weak concepts flagged.</p>
          </Card>
        ) : (
          <Card>
            <ul className="flex flex-col gap-2">
              {data.weak_concepts.map((w) => (
                <li key={w.concept} className="text-sm capitalize">
                  {w.concept}
                </li>
              ))}
            </ul>
          </Card>
        )}
      </section>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Per-Game Progress</h2>
        <div className="flex flex-col gap-2">
          {data.per_game_progress.map((g) => (
            <Card key={g.game_id}>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">{g.topic}</span>
                <div className="flex gap-2 items-center">
                  {g.is_completed && <Badge tone="green">Completed</Badge>}
                  <span className="text-xs text-[var(--color-text-secondary)]">
                    {g.mastery.toFixed(0)}% mastery
                  </span>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
