import { useState } from "react";
import type { AnswerResponse, FinalChallenge } from "../../types/api";
import { submitFinalChallengeAnswer } from "../../api/games";
import { extractErrorMessage } from "../../api/client";
import { Button } from "../ui/Button";
import { Badge } from "../ui";

function extractLetter(option: string): string {
  const match = option.match(/^([A-D])\)/);
  return match ? match[1] : option[0];
}

interface FinalChallengeFlowProps {
  gameId: string;
  challenge: FinalChallenge;
  onAnswered: (res: AnswerResponse) => void;
  onAllComplete: () => void;
}

export function FinalChallengeFlow({
  gameId,
  challenge,
  onAnswered,
  onAllComplete,
}: FinalChallengeFlowProps) {
  const [index, setIndex] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<AnswerResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const question = challenge.questions[index];
  const isLastQuestion = index === challenge.questions.length - 1;

  async function handleSubmit() {
    if (!selected) return;
    setError(null);
    setIsSubmitting(true);
    try {
      const res = await submitFinalChallengeAnswer(gameId, question.id, selected);
      setResult(res);
      onAnswered(res);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleContinue() {
    if (!result) return;
    if (result.world_event === "TOPIC_MASTERED") {
      onAllComplete();
      return;
    }
    if (isLastQuestion) {
      onAllComplete();
      return;
    }
    setIndex((i) => i + 1);
    setSelected(null);
    setResult(null);
  }

  function handleRetry() {
    setResult(null);
    setSelected(null);
  }

  return (
    <div className="gv-panel gv-panel-glow p-6 max-w-lg mx-auto">
      <div className="flex items-center justify-between mb-4">
        <Badge tone="red">⚔ Final Challenge</Badge>
        <span className="text-xs text-[var(--color-text-muted)]">
          Question {index + 1} / {challenge.questions.length}
        </span>
      </div>

      {error && (
        <div className="mb-4 px-4 py-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
          {error}
        </div>
      )}

      <h3 className="font-display text-lg font-semibold mb-5 leading-snug">
        {question.question_text}
      </h3>

      {!result ? (
        <>
          <div className="flex flex-col gap-2.5 mb-5">
            {question.options.map((opt) => {
              const letter = extractLetter(opt);
              const isSelected = selected === letter;
              return (
                <button
                  key={opt}
                  onClick={() => setSelected(letter)}
                  disabled={isSubmitting}
                  className={`text-left px-4 py-3 rounded-lg border text-sm transition-colors ${
                    isSelected
                      ? "border-[var(--color-neon-red)] bg-[var(--color-neon-red)]/10 text-[var(--color-text-primary)]"
                      : "border-[var(--color-border-subtle)] text-[var(--color-text-secondary)] hover:border-[var(--color-border-strong)]"
                  }`}
                >
                  {opt}
                </button>
              );
            })}
          </div>
          <Button onClick={handleSubmit} disabled={!selected} isLoading={isSubmitting} className="w-full">
            Submit Answer
          </Button>
        </>
      ) : (
        <div className="flex flex-col gap-4">
          <div
            className={`px-4 py-3 rounded-lg border text-sm ${
              result.correct
                ? "border-[var(--color-neon-green)]/40 bg-[var(--color-neon-green)]/10 text-[var(--color-neon-green)]"
                : "border-[var(--color-neon-red)]/40 bg-[var(--color-neon-red)]/10 text-[var(--color-neon-red)]"
            }`}
          >
            {result.correct ? `✓ Correct! +${result.xp_earned} XP` : "✗ Not quite"}
          </div>
          <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
            {result.explanation}
          </p>
          {!result.correct && result.hint && (
            <p className="text-xs text-[var(--color-neon-cyan-bright)]">💡 Hint: {result.hint}</p>
          )}
          {result.correct ? (
            <Button onClick={handleContinue} className="w-full">
              {result.world_event === "TOPIC_MASTERED" ? "Claim Victory" : "Next Question"}
            </Button>
          ) : (
            <Button onClick={handleRetry} variant="secondary" className="w-full">
              Try Again
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
