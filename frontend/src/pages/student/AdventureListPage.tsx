import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listGames } from "../../api/games";
import { extractErrorMessage } from "../../api/client";
import type { GameListItem } from "../../types/api";
import { LoadingScreen, ErrorState, EmptyState } from "../../components/ui";
import { GameCard } from "../../components/dashboard/GameCard";

export function AdventureListPage() {
  const [games, setGames] = useState<GameListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const data = await listGames(true);
      setGames(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  if (isLoading) return <LoadingScreen message="Loading your adventures..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold">My Adventures</h1>
        <Link to="/student/adventures/new" className="gv-btn-primary px-5 py-2.5 rounded-xl text-sm">
          + New Adventure
        </Link>
      </div>

      {games.length === 0 ? (
        <EmptyState
          title="No adventures yet"
          description="Generate your first adventure to start learning through play."
          icon="🗺️"
          action={
            <Link to="/student/adventures/new" className="gv-btn-primary px-5 py-2 rounded-lg text-sm">
              Generate an Adventure
            </Link>
          }
        />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {games.map((g) => (
            <GameCard key={g.id} game={g} />
          ))}
        </div>
      )}
    </div>
  );
}
