import { useState } from "react";
import type { QuestionOut } from "../../types/api";
import { Button } from "../ui/Button";
import { Badge } from "../ui";

interface CheckpointModalProps {
  question: QuestionOut;
  onSubmit: (answerLetter: string) => Promise<{
    correct: boolean;
    explanation: string;
    hint: string | null;
    retryAllowed: boolean;
  }>;
  onDone: (correct: boolean) => void;
}

function extractLetter(option: string): string {
  const match = option.match(/^([A-D])\)/);
  return match ? match[1] : option[0];
}

export function CheckpointModal({ question, onSubmit, onDone }: CheckpointModalProps) {
  const [selected, setSelected] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<{
    correct: boolean;
    explanation: string;
    hint: string | null;
  } | null>(null);

  async function handleSubmit() {
    if (!selected) return;
    setIsSubmitting(true);
    try {
      const res = await onSubmit(selected);
      setResult(res);
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleContinue() {
    if (!result) return;
    onDone(result.correct);
  }

  function handleRetry() {
    setResult(null);
    setSelected(null);
  }

  return (
    <div className="fixed inset-0 z-[999] flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
      <div className="gv-panel gv-panel-glow max-w-lg w-full p-6">
        <div className="flex items-center justify-between mb-4">
          <Badge tone="violet">Checkpoint</Badge>
          <span className="text-xs text-[var(--color-text-muted)]">{question.concept}</span>
        </div>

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
                        ? "border-[var(--color-neon-violet)] bg-[var(--color-neon-violet)]/10 text-[var(--color-text-primary)]"
                        : "border-[var(--color-border-subtle)] text-[var(--color-text-secondary)] hover:border-[var(--color-border-strong)]"
                    }`}
                  >
                    {opt}
                  </button>
                );
              })}
            </div>
            <Button
              onClick={handleSubmit}
              disabled={!selected}
              isLoading={isSubmitting}
              className="w-full"
            >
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
              {result.correct ? "✓ Correct!" : "✗ Not quite"}
            </div>
            <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
              {result.explanation}
            </p>
            {!result.correct && result.hint && (
              <p className="text-xs text-[var(--color-neon-cyan-bright)]">
                💡 Hint: {result.hint}
              </p>
            )}
            {result.correct ? (
              <Button onClick={handleContinue} className="w-full">
                Continue Adventure
              </Button>
            ) : (
              <Button onClick={handleRetry} variant="secondary" className="w-full">
                Try Again
              </Button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
