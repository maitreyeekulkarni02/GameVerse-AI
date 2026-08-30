import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listTeacherGames } from "../../api/verification";
import { extractErrorMessage } from "../../api/client";
import type { GameListItem, VerificationStatus } from "../../types/api";
import { LoadingScreen, ErrorState, EmptyState, Badge } from "../../components/ui";

const filters: { label: string; value: VerificationStatus | "ALL" }[] = [
  { label: "Pending", value: "PENDING" },
  { label: "Verified", value: "VERIFIED" },
  { label: "Rejected", value: "REJECTED" },
  { label: "All", value: "ALL" },
];

export function TeacherReviewListPage() {
  const [filter, setFilter] = useState<VerificationStatus | "ALL">("PENDING");
  const [games, setGames] = useState<GameListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load(f: VerificationStatus | "ALL") {
    setIsLoading(true);
    setError(null);
    try {
      const data = await listTeacherGames(f === "ALL" ? undefined : f);
      setGames(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load(filter);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filter]);

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-bold">Review Games</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Verify AI-generated adventures before students play them.
        </p>
      </div>

      <div className="flex gap-2">
        {filters.map((f) => (
          <button
            key={f.value}
            onClick={() => setFilter(f.value)}
            className={`px-3.5 py-1.5 rounded-lg text-sm transition-colors ${
              filter === f.value
                ? "bg-[var(--color-neon-cyan)]/15 border border-[var(--color-neon-cyan)]/40 text-[var(--color-neon-cyan-bright)]"
                : "border border-[var(--color-border-subtle)] text-[var(--color-text-secondary)]"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <LoadingScreen message="Loading games..." />
      ) : error ? (
        <ErrorState message={error} onRetry={() => load(filter)} />
      ) : games.length === 0 ? (
        <EmptyState title="No games found" description="Nothing matches this filter." icon="🗂️" />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {games.map((g) => (
            <Link
              key={g.id}
              to={`/teacher/review/${g.id}`}
              className="gv-panel p-5 block transition-transform hover:-translate-y-0.5 hover:border-[var(--color-neon-cyan)]/40"
            >
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold text-sm">{g.title}</h3>
                <Badge
                  tone={
                    g.verification_status === "VERIFIED"
                      ? "green"
                      : g.verification_status === "REJECTED"
                      ? "red"
                      : "gold"
                  }
                >
                  {g.verification_status}
                </Badge>
              </div>
              <p className="text-xs text-[var(--color-text-muted)] mb-2">{g.topic}</p>
              <p className="text-xs text-[var(--color-text-secondary)]">
                Compatibility: {Math.round(g.compatibility_score)}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
