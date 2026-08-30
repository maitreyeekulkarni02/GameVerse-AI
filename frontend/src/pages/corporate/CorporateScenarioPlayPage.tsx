import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getScenario, answerScenarioQuestion } from "../../api/corporate";
import { extractErrorMessage } from "../../api/client";
import type { CorporateAnswerResponse, CorporateScenarioOut } from "../../types/api";
import { LoadingScreen, ErrorState, Badge, Card } from "../../components/ui";
import { Button } from "../../components/ui/Button";

function extractLetter(option: string): string {
  const match = option.match(/^([A-D])\)/);
  return match ? match[1] : option[0];
}

type Phase = "loading" | "error" | "intro" | "playing" | "complete";

export function CorporateScenarioPlayPage() {
  const { scenarioId } = useParams<{ scenarioId: string }>();
  const navigate = useNavigate();

  const [phase, setPhase] = useState<Phase>("loading");
  const [error, setError] = useState<string | null>(null);
  const [scenario, setScenario] = useState<CorporateScenarioOut | null>(null);

  const [index, setIndex] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<CorporateAnswerResponse | null>(null);
  const [answeredIds, setAnsweredIds] = useState<Set<string>>(new Set());

  async function load() {
    if (!scenarioId) return;
    setPhase("loading");
    setError(null);
    try {
      const data = await getScenario(scenarioId);
      setScenario(data);
      setPhase("intro");
    } catch (err) {
      setError(extractErrorMessage(err));
      setPhase("error");
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scenarioId]);

  if (phase === "loading") return <LoadingScreen message="Loading scenario..." />;
  if (phase === "error") return <ErrorState message={error ?? "Something went wrong"} onRetry={load} />;
  if (!scenario) return null;

  const question = scenario.questions[index];

  async function handleSubmit() {
    if (!scenarioId || !selected || !question) return;
    setIsSubmitting(true);
    try {
      const res = await answerScenarioQuestion(scenarioId, question.id, selected);
      setResult(res);
      if (res.correct) setAnsweredIds((prev) => new Set(prev).add(question.id));
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleContinue() {
    if (!result) return;
    if (result.is_completed) {
      setPhase("complete");
      return;
    }
    const nextIndex = index + 1 < scenario!.questions.length ? index + 1 : index;
    setIndex(nextIndex);
    setSelected(null);
    setResult(null);
  }

  function handleRetry() {
    setResult(null);
    setSelected(null);
  }

  if (phase === "intro") {
    return (
      <div className="max-w-xl mx-auto text-center py-10">
        <Badge tone="green">{scenario.domain}</Badge>
        <h1 className="font-display text-3xl font-bold mt-4 mb-4">{scenario.title}</h1>
        <p className="text-[var(--color-text-secondary)] leading-relaxed mb-6">{scenario.scenario}</p>
        <Card className="text-left mb-8">
          <h3 className="font-semibold text-sm mb-2">Learning Objectives</h3>
          <ul className="list-disc list-inside text-sm text-[var(--color-text-secondary)]">
            {scenario.learning_objectives.map((o) => (
              <li key={o}>{o}</li>
            ))}
          </ul>
        </Card>
        <Button onClick={() => setPhase("playing")} size="lg">
          Begin Simulation →
        </Button>
      </div>
    );
  }

  if (phase === "complete") {
    return (
      <div className="max-w-xl mx-auto text-center py-16">
        <div className="text-6xl mb-4">🏆</div>
        <h1 className="font-display text-3xl font-bold mb-3">Simulation Complete!</h1>
        <p className="text-[var(--color-text-secondary)] mb-2">
          Skill Score: <span className="text-[var(--color-neon-gold)] font-bold">{result?.skill_score.toFixed(0)}%</span>
        </p>
        <p className="text-sm text-[var(--color-text-muted)] mb-8">
          {answeredIds.size} / {scenario.questions.length} decision points answered correctly
        </p>
        <Button onClick={() => navigate("/corporate")}>Back to Dashboard</Button>
      </div>
    );
  }

  return (
    <div className="gv-panel gv-panel-glow p-6 max-w-lg mx-auto">
      <div className="flex items-center justify-between mb-4">
        <Badge tone="green">Decision Point</Badge>
        <span className="text-xs text-[var(--color-text-muted)]">
          {index + 1} / {scenario.questions.length}
        </span>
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
                      ? "border-[var(--color-neon-green)] bg-[var(--color-neon-green)]/10 text-[var(--color-text-primary)]"
                      : "border-[var(--color-border-subtle)] text-[var(--color-text-secondary)] hover:border-[var(--color-border-strong)]"
                  }`}
                >
                  {opt}
                </button>
              );
            })}
          </div>
          <Button onClick={handleSubmit} disabled={!selected} isLoading={isSubmitting} className="w-full">
            Submit Decision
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
            {result.correct ? "✓ Correct decision" : "✗ Reconsider"} · Skill Score: {result.skill_score.toFixed(0)}%
          </div>
          <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">{result.explanation}</p>
          {result.correct ? (
            <Button onClick={handleContinue} className="w-full">
              {result.is_completed ? "Finish Simulation" : "Next Decision Point"}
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
