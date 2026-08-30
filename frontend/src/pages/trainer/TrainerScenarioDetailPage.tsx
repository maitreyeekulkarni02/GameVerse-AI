import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getScenario, verifyScenario } from "../../api/corporate";
import { extractErrorMessage } from "../../api/client";
import type { CorporateScenarioOut } from "../../types/api";
import { LoadingScreen, ErrorState, Badge, Card } from "../../components/ui";
import { Button } from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";

export function TrainerScenarioDetailPage() {
  const { scenarioId } = useParams<{ scenarioId: string }>();
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [scenario, setScenario] = useState<CorporateScenarioOut | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function load() {
    if (!scenarioId) return;
    setIsLoading(true);
    setError(null);
    try {
      setScenario(await getScenario(scenarioId));
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scenarioId]);

  async function handleDecision(decision: "verify" | "reject") {
    if (!scenarioId) return;
    setIsSubmitting(true);
    try {
      await verifyScenario(scenarioId, decision, feedback);
      showToast(decision === "verify" ? "Scenario verified!" : "Scenario rejected.", "success");
      navigate("/trainer/scenarios");
    } catch (err) {
      showToast(extractErrorMessage(err), "error");
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) return <LoadingScreen message="Loading scenario..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!scenario) return null;

  return (
    <div className="flex flex-col gap-6 max-w-3xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold">{scenario.title}</h1>
          <p className="text-sm text-[var(--color-text-secondary)]">{scenario.domain}</p>
        </div>
        <Badge tone={scenario.verification_status === "VERIFIED" ? "green" : "gold"}>
          {scenario.verification_status}
        </Badge>
      </div>

      <Card>
        <h3 className="font-semibold text-sm mb-2">Scenario Narrative</h3>
        <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
          {scenario.scenario}
        </p>
      </Card>

      <Card>
        <h3 className="font-semibold text-sm mb-3">Decision Points</h3>
        <ul className="flex flex-col gap-2">
          {scenario.decision_points.map((dp, i) => (
            <li key={i} className="text-sm">
              <span className="font-medium">{dp.title}</span>
              <span className="text-[var(--color-text-muted)]"> — {dp.description}</span>
            </li>
          ))}
        </ul>
      </Card>

      <Card>
        <h3 className="font-semibold text-sm mb-3">Questions ({scenario.questions.length})</h3>
        <div className="flex flex-col gap-3">
          {scenario.questions.map((q) => (
            <div key={q.id} className="text-sm border-b border-[var(--color-border-subtle)] last:border-0 pb-3">
              <p className="mb-1">{q.question_text}</p>
              <p className="text-xs text-[var(--color-neon-green)]">Correct: {q.correct_answer}</p>
            </div>
          ))}
        </div>
      </Card>

      {scenario.verification_status === "PENDING" && (
        <Card glow>
          <h3 className="font-semibold text-sm mb-3">Verification Decision</h3>
          <textarea
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            rows={3}
            placeholder="Feedback for this scenario..."
            className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none mb-3"
          />
          <div className="flex gap-3">
            <Button onClick={() => handleDecision("verify")} isLoading={isSubmitting} className="flex-1">
              ✓ Verify
            </Button>
            <Button onClick={() => handleDecision("reject")} variant="danger" isLoading={isSubmitting} className="flex-1">
              ✗ Reject
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
}
