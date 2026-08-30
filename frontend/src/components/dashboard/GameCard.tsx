import { useNavigate } from "react-router-dom";
import { Badge, ProgressBar } from "../ui";
import type { GameListItem } from "../../types/api";

const statusTone: Record<string, "violet" | "cyan" | "gold" | "green" | "neutral"> = {
  DRAFT: "neutral",
  GENERATED: "cyan",
  IN_PROGRESS: "gold",
  COMPLETED: "green",
  VERIFIED: "violet",
};

export function GameCard({
  game,
  mastery,
}: {
  game: GameListItem;
  mastery?: number;
}) {
  const navigate = useNavigate();
  return (
    <div
      onClick={() => navigate(`/student/adventures/${game.id}`)}
      className="gv-panel p-5 cursor-pointer transition-transform hover:-translate-y-0.5 hover:border-[var(--color-neon-violet)]/40"
    >
      <div className="flex items-start justify-between mb-3">
        <h3 className="font-display font-semibold text-base leading-tight pr-2">
          {game.title}
        </h3>
        <Badge tone={statusTone[game.status] ?? "neutral"}>{game.status}</Badge>
      </div>
      <p className="text-xs text-[var(--color-text-secondary)] mb-3">{game.topic}</p>
      {typeof mastery === "number" && (
        <ProgressBar value={mastery} label="Mastery" />
      )}
      <div className="flex items-center justify-between mt-3">
        {game.verification_status === "VERIFIED" ? (
          <Badge tone="green">✓ Verified</Badge>
        ) : game.verification_status === "REJECTED" ? (
          <Badge tone="red">Rejected</Badge>
        ) : (
          <Badge tone="neutral">Pending Review</Badge>
        )}
        <span className="text-xs text-[var(--color-text-muted)]">
          Score {Math.round(game.compatibility_score)}
        </span>
      </div>
    </div>
  );
}
