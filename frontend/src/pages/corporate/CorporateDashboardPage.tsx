import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getCorporateDashboard } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import type { CorporateDashboardEmployee } from "../../types/api";
import { LoadingScreen, ErrorState, Card, Badge, EmptyState } from "../../components/ui";
import { useAuth } from "../../context/AuthContext";

function isEmployeeView(data: unknown): data is CorporateDashboardEmployee {
  return !!data && typeof data === "object" && "skill_scores" in data;
}

export function CorporateDashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<CorporateDashboardEmployee | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const res = await getCorporateDashboard();
      if (isEmployeeView(res)) setData(res);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading your training dashboard..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  if (!data) {
    // TRAINER/ADMIN accounts visiting /corporate get the team-wide shape,
    // which is handled by the trainer dashboard — redirect visually here.
    return (
      <EmptyState
        title="Trainer account detected"
        description="Trainers manage scenarios from the Trainer Console."
        icon="🏢"
      />
    );
  }

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="font-display text-2xl font-bold">
          Welcome, {user?.name.split(" ")[0]}
        </h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Your corporate training progress.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Completed Scenarios</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-green)]">
            {data.completion.completed} / {data.completion.total_attempted || 0}
          </div>
        </Card>
        <Card>
          <div className="text-xs text-[var(--color-text-muted)] mb-1">Assigned Scenarios</div>
          <div className="text-2xl font-display font-bold text-[var(--color-neon-cyan-bright)]">
            {data.assigned_scenarios.length}
          </div>
        </Card>
      </div>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Your Scenarios</h2>
        {data.assigned_scenarios.length === 0 ? (
          <EmptyState title="No scenarios assigned yet" icon="🏢" />
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.assigned_scenarios.map((s) => {
              const score = data.skill_scores.find((sc) => sc.scenario_id === s.scenario_id);
              return (
                <Link
                  key={s.scenario_id}
                  to={`/corporate/scenarios/${s.scenario_id}`}
                  className="gv-panel p-5 block transition-transform hover:-translate-y-0.5 hover:border-[var(--color-neon-green)]/40"
                >
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="font-semibold text-sm">{s.title}</h3>
                    {score?.is_completed && <Badge tone="green">Complete</Badge>}
                  </div>
                  <p className="text-xs text-[var(--color-text-muted)] mb-2">{s.domain}</p>
                  {score && (
                    <p className="text-xs text-[var(--color-text-secondary)]">
                      Skill score: {score.skill_score.toFixed(0)}%
                    </p>
                  )}
                </Link>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
