import { useEffect, useState } from "react";
import { getTeacherDoubts, answerDoubt } from "../../api/doubts";
import { extractErrorMessage } from "../../api/client";
import type { DoubtOut } from "../../types/api";
import { LoadingScreen, ErrorState, EmptyState, Badge } from "../../components/ui";
import { Button } from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";

export function TeacherDoubtsPage() {
  const { showToast } = useToast();
  const [doubts, setDoubts] = useState<DoubtOut[]>([]);
  const [openOnly, setOpenOnly] = useState(true);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [submittingId, setSubmittingId] = useState<string | null>(null);

  async function load(filterOpen: boolean) {
    setIsLoading(true);
    setError(null);
    try {
      setDoubts(await getTeacherDoubts(filterOpen));
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load(openOnly);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [openOnly]);

  async function handleAnswer(doubtId: string) {
    const answer = drafts[doubtId]?.trim();
    if (!answer) return;
    setSubmittingId(doubtId);
    try {
      await answerDoubt(doubtId, answer);
      showToast("Doubt answered!", "success");
      load(openOnly);
    } catch (err) {
      showToast(extractErrorMessage(err), "error");
    } finally {
      setSubmittingId(null);
    }
  }

  return (
    <div className="flex flex-col gap-6 max-w-2xl mx-auto">
      <div className="flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold">Student Doubts</h1>
        <button
          onClick={() => setOpenOnly((v) => !v)}
          className="text-xs px-3 py-1.5 rounded-full bg-white/5 border border-white/10"
        >
          {openOnly ? "Showing: Open only" : "Showing: All"}
        </button>
      </div>

      {isLoading ? (
        <LoadingScreen message="Loading doubts..." />
      ) : error ? (
        <ErrorState message={error} onRetry={() => load(openOnly)} />
      ) : doubts.length === 0 ? (
        <EmptyState title="No doubts" description="Nothing here right now." icon="✨" />
      ) : (
        <div className="flex flex-col gap-4">
          {doubts.map((d) => (
            <div key={d.id} className="gv-panel p-5">
              <div className="flex items-center justify-between mb-2">
                <Badge tone={d.status === "ANSWERED" ? "green" : "gold"}>{d.status}</Badge>
                <span className="text-xs text-[var(--color-text-muted)]">
                  {new Date(d.created_at).toLocaleDateString()}
                </span>
              </div>
              <p className="text-sm mb-3">{d.message}</p>

              {d.status === "ANSWERED" ? (
                <div className="text-sm text-[var(--color-text-secondary)] pt-2 border-t border-[var(--color-border-subtle)]">
                  <span className="text-[var(--color-neon-cyan-bright)] font-medium">Your answer: </span>
                  {d.answer}
                </div>
              ) : (
                <div className="flex flex-col gap-2 pt-2 border-t border-[var(--color-border-subtle)]">
                  <textarea
                    value={drafts[d.id] ?? ""}
                    onChange={(e) => setDrafts((prev) => ({ ...prev, [d.id]: e.target.value }))}
                    rows={2}
                    placeholder="Write your answer..."
                    className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none"
                  />
                  <Button
                    size="sm"
                    onClick={() => handleAnswer(d.id)}
                    isLoading={submittingId === d.id}
                    disabled={!drafts[d.id]?.trim()}
                    className="self-end"
                  >
                    Send Answer
                  </Button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
