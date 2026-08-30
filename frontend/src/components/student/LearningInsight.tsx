import type { ProgressOut } from "../../types/api";
import { Card, ProgressBar, Badge } from "../ui";
import { Button } from "../ui/Button";

interface LearningInsightProps {
  progress: ProgressOut;
  onPractice: (concept?: string) => void;
}

export function LearningInsight({ progress, onPractice }: LearningInsightProps) {
  // If the user has not attempted anything, hide the insight panel
  if (progress.attempt_count === 0) return null;

  const hasWeakConcepts = progress.weak_concepts && progress.weak_concepts.length > 0;
  const hasMasteredConcepts = progress.mastered_concepts && progress.mastered_concepts.length > 0;

  return (
    <Card glow className="mt-4 border border-[var(--color-border-subtle)] bg-[var(--color-surface)]">
      <div className="flex items-center justify-between mb-4 border-b border-[var(--color-border-subtle)] pb-3">
        <h3 className="font-display font-bold text-base text-[var(--color-neon-cyan-bright)] flex items-center gap-2">
          💡 Learning Insights
        </h3>
        <Badge tone={progress.mastery >= 80 ? "green" : progress.mastery >= 50 ? "gold" : "violet"}>
          Mastery Level
        </Badge>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-5">
        <div className="flex flex-col gap-4">
          <ProgressBar
            label="Topic Mastery"
            value={progress.mastery}
            colorClass="bg-gradient-to-r from-[var(--color-neon-violet)] to-[var(--color-neon-cyan)]"
          />
          <ProgressBar
            label="User Confidence"
            value={progress.confidence}
            colorClass="bg-gradient-to-r from-[var(--color-neon-cyan)] to-[var(--color-neon-green)]"
          />
          <div className="flex items-center justify-between text-xs text-[var(--color-text-secondary)] mt-1 bg-[var(--color-void-800)] p-2.5 rounded-lg border border-[var(--color-border-subtle)]">
            <span>Attempts: {progress.attempt_count}</span>
            <span>Accuracy: {((progress.correct_answers / (progress.attempt_count || 1)) * 100).toFixed(0)}%</span>
          </div>
        </div>

        <div className="flex flex-col gap-3">
          {hasWeakConcepts ? (
            <div className="bg-[var(--color-neon-red)]/5 border border-[var(--color-neon-red)]/20 p-3 rounded-lg">
              <span className="text-xs font-semibold text-[var(--color-neon-red)] block mb-1">
                ⚠️ Areas for Improvement
              </span>
              <p className="text-xs text-[var(--color-text-secondary)] mb-3 leading-relaxed">
                You're having difficulty with these concepts. Click to practice:
              </p>
              <div className="flex flex-col gap-2">
                {progress.weak_concepts.map((concept) => (
                  <div
                    key={concept}
                    className="flex items-center justify-between gap-3 bg-[var(--color-neon-red)]/[0.04] border border-[var(--color-neon-red)]/10 px-3 py-1.5 rounded-lg"
                  >
                    <span className="text-[10px] font-bold text-[var(--color-neon-red)] uppercase font-mono">
                      {concept}
                    </span>
                    <button
                      onClick={() => onPractice(concept)}
                      className="text-[10px] text-[var(--color-neon-cyan-bright)] hover:underline font-semibold flex items-center gap-1"
                    >
                      🎯 Practice
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="bg-[var(--color-neon-green)]/5 border border-[var(--color-neon-green)]/20 p-3 rounded-lg text-xs text-[var(--color-text-secondary)]">
              🎉 <span className="font-semibold text-[var(--color-neon-green)]">Great start!</span> Keep answering correctly to unlock insights on potential weak points.
            </div>
          )}

          {hasMasteredConcepts && (
            <div className="bg-[var(--color-neon-green)]/5 border border-[var(--color-neon-green)]/20 p-3 rounded-lg">
              <span className="text-xs font-semibold text-[var(--color-neon-green)] block mb-1">
                🌟 Mastered Concepts
              </span>
              <div className="flex flex-wrap gap-1.5 mt-1.5">
                {progress.mastered_concepts.map((concept) => (
                  <span
                    key={concept}
                    className="text-[10px] px-2 py-0.5 rounded-md bg-[var(--color-neon-green)]/10 text-[var(--color-neon-green)] border border-[var(--color-neon-green)]/20 uppercase font-mono"
                  >
                    {concept}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="flex justify-end gap-3 border-t border-[var(--color-border-subtle)] pt-3">
        <Button variant="secondary" size="sm" onClick={() => onPractice()}>
          🔄 Practice All Weak
        </Button>
      </div>
    </Card>
  );
}
