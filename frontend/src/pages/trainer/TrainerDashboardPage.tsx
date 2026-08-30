import { useEffect, useState } from "react";
import { getCorporateDashboard } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import type { CorporateDashboardTrainer } from "../../types/api";
import { LoadingScreen, ErrorState, Card, Badge } from "../../components/ui";

function isTrainerView(
  data: unknown
): data is CorporateDashboardTrainer {
  return !!data && typeof data === "object" && "team_statistics" in data;
}

export function TrainerDashboardPage() {
  const [data, setData] = useState<CorporateDashboardTrainer | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const res = await getCorporateDashboard();
      if (isTrainerView(res)) setData(res);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading trainer dashboard..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!data) return null;

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="font-display text-2xl font-bold">Trainer Console</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Manage corporate training simulations and review results.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Employees Participated</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {data.team_statistics.total_employees_participated}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Avg. Skill Score</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-gold)]">
            {data.team_statistics.average_skill_score.toFixed(1)}%
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Completed</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-green)]">
            {data.team_statistics.completed_count}
          </div>
        </Card>
      </div>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Scenarios</h2>
        <div className="flex flex-col gap-2">
          {data.assigned_scenarios.map((s) => (
            <div key={s.scenario_id} className="gv-panel p-4 flex items-center justify-between">
              <div>
                <div className="text-sm font-medium">{s.title}</div>
                <div className="text-xs text-[var(--color-text-muted)]">{s.domain}</div>
              </div>
              <Badge tone={s.verification_status === "VERIFIED" ? "green" : "gold"}>
                {s.verification_status}
              </Badge>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
