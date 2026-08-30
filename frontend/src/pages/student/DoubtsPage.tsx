import { useEffect, useState, type FormEvent } from "react";
import { getMyDoubts, submitDoubt, askMentor } from "../../api/doubts";
import { listGames } from "../../api/games";
import { extractErrorMessage } from "../../api/client";
import type { DoubtOut, GameListItem } from "../../types/api";
import { LoadingScreen, ErrorState, Badge, EmptyState } from "../../components/ui";
import { Button } from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";

export function DoubtsPage() {
  const { showToast } = useToast();
  const [doubts, setDoubts] = useState<DoubtOut[]>([]);
  const [myGames, setMyGames] = useState<GameListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [doubtMessage, setDoubtMessage] = useState("");
  const [isSubmittingDoubt, setIsSubmittingDoubt] = useState(false);

  const [mentorGameId, setMentorGameId] = useState<string>("");
  const [mentorQuestion, setMentorQuestion] = useState("");
  const [mentorAnswer, setMentorAnswer] = useState<string | null>(null);
  const [isAskingMentor, setIsAskingMentor] = useState(false);

  async function load() {
    setIsLoading(true);
    setError(null);
    try {
      const [doubtsData, gamesData] = await Promise.all([getMyDoubts(), listGames(true)]);
      setDoubts(doubtsData);
      setMyGames(gamesData);
      if (gamesData.length > 0) setMentorGameId(gamesData[0].id);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleSubmitDoubt(e: FormEvent) {
    e.preventDefault();
    if (!doubtMessage.trim()) return;
    setIsSubmittingDoubt(true);
    try {
      await submitDoubt({ message: doubtMessage.trim() });
      setDoubtMessage("");
      showToast("Doubt submitted! A teacher will respond soon.", "success");
      load();
    } catch (err) {
      showToast(extractErrorMessage(err), "error");
    } finally {
      setIsSubmittingDoubt(false);
    }
  }

  async function handleAskMentor(e: FormEvent) {
    e.preventDefault();
    if (!mentorQuestion.trim() || !mentorGameId) return;
    setIsAskingMentor(true);
    setMentorAnswer(null);
    try {
      const res = await askMentor({ game_id: mentorGameId, message: mentorQuestion.trim() });
      setMentorAnswer(res.explanation);
    } catch (err) {
      showToast(extractErrorMessage(err), "error");
    } finally {
      setIsAskingMentor(false);
    }
  }

  if (isLoading) return <LoadingScreen message="Loading your doubts..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="flex flex-col gap-8 max-w-2xl mx-auto">
      <div>
        <h1 className="font-display text-2xl font-bold">Doubts & AI Mentor</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Stuck on something? Ask a question or check in with your teacher.
        </p>
      </div>

      <form onSubmit={handleSubmitDoubt} className="gv-panel p-5 flex flex-col gap-3">
        <label className="text-xs font-medium text-[var(--color-text-secondary)]">
          Submit a doubt to your teacher
        </label>
        <textarea
          value={doubtMessage}
          onChange={(e) => setDoubtMessage(e.target.value)}
          rows={3}
          placeholder="I don't understand why..."
          className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none"
        />
        <Button type="submit" isLoading={isSubmittingDoubt} disabled={!doubtMessage.trim()}>
          Submit Doubt
        </Button>
      </form>

      <section>
        <h2 className="font-display text-lg font-semibold mb-3">Your Doubts</h2>
        {doubts.length === 0 ? (
          <EmptyState title="No doubts yet" description="Questions you submit will appear here." icon="❓" />
        ) : (
          <div className="flex flex-col gap-3">
            {doubts.map((d) => (
              <div key={d.id} className="gv-panel p-4">
                <div className="flex items-center justify-between mb-2">
                  <Badge tone={d.status === "ANSWERED" ? "green" : "gold"}>{d.status}</Badge>
                  <span className="text-xs text-[var(--color-text-muted)]">
                    {new Date(d.created_at).toLocaleDateString()}
                  </span>
                </div>
                <p className="text-sm mb-2">{d.message}</p>
                {d.status === "ANSWERED" && (
                  <div className="mt-2 pt-2 border-t border-[var(--color-border-subtle)] text-sm text-[var(--color-text-secondary)]">
                    <span className="text-[var(--color-neon-cyan-bright)] font-medium">Answer: </span>
                    {d.answer}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      <form onSubmit={handleAskMentor} className="gv-panel p-5 flex flex-col gap-3">
        <label className="text-xs font-medium text-[var(--color-text-secondary)]">
          Ask the AI Mentor
        </label>
        {myGames.length === 0 ? (
          <p className="text-sm text-[var(--color-text-secondary)]">
            Generate an adventure first — the mentor grounds its answers in a specific adventure's content.
          </p>
        ) : (
          <>
            <select
              value={mentorGameId}
              onChange={(e) => setMentorGameId(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
            >
              {myGames.map((g) => (
                <option key={g.id} value={g.id}>
                  {g.title} — {g.topic}
                </option>
              ))}
            </select>
            <textarea
              value={mentorQuestion}
              onChange={(e) => setMentorQuestion(e.target.value)}
              rows={2}
              placeholder="Why is this concept important?"
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none"
            />
            <Button type="submit" variant="secondary" isLoading={isAskingMentor} disabled={!mentorQuestion.trim()}>
              Ask Mentor
            </Button>
          </>
        )}
        {mentorAnswer && (
          <p className="text-sm text-[var(--color-text-secondary)] pt-2 border-t border-[var(--color-border-subtle)]">
            {mentorAnswer}
          </p>
        )}
      </form>
    </div>
  );
}
