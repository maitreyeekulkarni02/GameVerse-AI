import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listScenarios } from "../../api/corporate";
import { extractErrorMessage } from "../../api/client";
import type { CorporateScenarioOut } from "../../types/api";
import { LoadingScreen, ErrorState, EmptyState, Badge } from "../../components/ui";

export function CorporateScenarioListPage() {
  const [scenarios, setScenarios] = useState<CorporateScenarioOut[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      setScenarios(await listScenarios());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading scenarios..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="flex flex-col gap-6">
      <h1 className="font-display text-2xl font-bold">Training Scenarios</h1>

      {scenarios.length === 0 ? (
        <EmptyState title="No scenarios available" icon="🏢" />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {scenarios.map((s) => (
            <Link
              key={s.id}
              to={`/corporate/scenarios/${s.id}`}
              className="gv-panel p-5 block transition-transform hover:-translate-y-0.5 hover:border-[var(--color-neon-green)]/40"
            >
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold text-sm">{s.title}</h3>
                {s.verification_status === "VERIFIED" && <Badge tone="green">✓ Verified</Badge>}
              </div>
              <p className="text-xs text-[var(--color-text-muted)] mb-2">{s.domain}</p>
              <p className="text-xs text-[var(--color-text-secondary)] leading-relaxed line-clamp-2">
                {s.description}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
