import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getTeacherGame, verifyGame, rejectGame } from "../../api/verification";
import { listChapters } from "../../api/games";
import { getGameAnalytics } from "../../api/dashboard";
import { extractErrorMessage } from "../../api/client";
import type { ChapterOut, GameOut } from "../../types/api";
import { LoadingScreen, ErrorState, Badge, Card } from "../../components/ui";
import { Button } from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";

interface GameAnalyticsShape {
  players: number;
  average_mastery: number;
  average_confidence: number;
  completion_rate: number;
  quiz_accuracy: number;
}

export function TeacherReviewDetailPage() {
  const { gameId } = useParams<{ gameId: string }>();
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [game, setGame] = useState<GameOut | null>(null);
  const [chapters, setChapters] = useState<ChapterOut[]>([]);
  const [gameAnalytics, setGameAnalytics] = useState<GameAnalyticsShape | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [feedback, setFeedback] = useState("");
  const [score, setScore] = useState<number>(0);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function load() {
    if (!gameId) return;
    setIsLoading(true);
    setError(null);
    try {
      const [g, c] = await Promise.all([getTeacherGame(gameId), listChapters(gameId)]);
      setGame(g);
      setChapters(c);
      setScore(Math.round(g.compatibility_score));
      try {
        const analytics = (await getGameAnalytics(gameId)) as GameAnalyticsShape;
        setGameAnalytics(analytics);
      } catch {
        // Analytics are a supplementary enhancement; a failure here
        // shouldn't block the core review/verify workflow.
        setGameAnalytics(null);
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gameId]);

  async function handleDecision(decision: "verify" | "reject") {
    if (!gameId) return;
    setIsSubmitting(true);
    try {
      const fn = decision === "verify" ? verifyGame : rejectGame;
      await fn(gameId, { decision, feedback, compatibility_score: score });
      showToast(
        decision === "verify" ? "Game verified!" : "Game rejected.",
        decision === "verify" ? "success" : "info"
      );
      navigate("/teacher/review");
    } catch (err) {
      showToast(extractErrorMessage(err), "error");
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) return <LoadingScreen message="Loading game details..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!game) return null;

  return (
    <div className="flex flex-col gap-6 max-w-3xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold">{game.title}</h1>
          <p className="text-sm text-[var(--color-text-secondary)]">{game.topic}</p>
        </div>
        <Badge
          tone={
            game.verification_status === "VERIFIED"
              ? "green"
              : game.verification_status === "REJECTED"
              ? "red"
              : "gold"
          }
        >
          {game.verification_status}
        </Badge>
      </div>

      <Card>
        <h3 className="font-semibold text-sm mb-2">Story Preview</h3>
        <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
          {game.story_preview}
        </p>
      </Card>

      <Card>
        <h3 className="font-semibold text-sm mb-3">Learning Objectives</h3>
        <ul className="list-disc list-inside text-sm text-[var(--color-text-secondary)] flex flex-col gap-1">
          {game.learning_objectives.map((o) => (
            <li key={o}>{o}</li>
          ))}
        </ul>
      </Card>

      <Card>
        <h3 className="font-semibold text-sm mb-3">Chapters ({chapters.length})</h3>
        <div className="flex flex-col gap-2">
          {chapters.map((c) => (
            <div key={c.id} className="flex items-center justify-between text-sm border-b border-[var(--color-border-subtle)] last:border-0 py-2">
              <span>
                {c.chapter_number}. {c.title}
              </span>
              <Badge tone="neutral">{c.gameplay_type}</Badge>
            </div>
          ))}
        </div>
      </Card>

      {gameAnalytics && gameAnalytics.players > 0 && (
        <Card>
          <h3 className="font-semibold text-sm mb-3">Player Performance</h3>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-[var(--color-text-muted)]">Players</span>
              <div className="font-medium">{gameAnalytics.players}</div>
            </div>
            <div>
              <span className="text-[var(--color-text-muted)]">Avg. Mastery</span>
              <div className="font-medium">{gameAnalytics.average_mastery.toFixed(0)}%</div>
            </div>
            <div>
              <span className="text-[var(--color-text-muted)]">Quiz Accuracy</span>
              <div className="font-medium">{gameAnalytics.quiz_accuracy.toFixed(0)}%</div>
            </div>
            <div>
              <span className="text-[var(--color-text-muted)]">Completion Rate</span>
              <div className="font-medium">{gameAnalytics.completion_rate.toFixed(0)}%</div>
            </div>
          </div>
        </Card>
      )}

      {game.verification_status === "PENDING" && (
        <Card glow>
          <h3 className="font-semibold text-sm mb-3">Verification Decision</h3>
          <div className="flex flex-col gap-3">
            <div>
              <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
                Compatibility Score (0-100)
              </label>
              <input
                type="number"
                min={0}
                max={100}
                value={score}
                onChange={(e) => setScore(Number(e.target.value))}
                className="gv-input w-full px-3.5 py-2 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
                Feedback
              </label>
              <textarea
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                rows={3}
                placeholder="Great pacing and clear checkpoints..."
                className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none"
              />
            </div>
            <div className="flex gap-3 mt-2">
              <Button onClick={() => handleDecision("verify")} isLoading={isSubmitting} className="flex-1">
                ✓ Verify
              </Button>
              <Button
                onClick={() => handleDecision("reject")}
                variant="danger"
                isLoading={isSubmitting}
                className="flex-1"
              >
                ✗ Reject
              </Button>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
}
