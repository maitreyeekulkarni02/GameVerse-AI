import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { createScenario } from "../../api/corporate";
import { extractErrorMessage } from "../../api/client";
import { Button } from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";
import type { CorporateDomain } from "../../types/api";

const domains: CorporateDomain[] = [
  "BANKING",
  "CYBERSECURITY",
  "COMPLIANCE",
  "HR",
  "SALES",
  "CUSTOMER_SERVICE",
];

interface DraftQuestion {
  question_text: string;
  options: string[];
  correct_answer: string;
  explanation: string;
  concept: string;
}

function emptyQuestion(): DraftQuestion {
  return {
    question_text: "",
    options: ["A) ", "B) ", "C) ", "D) "],
    correct_answer: "A",
    explanation: "",
    concept: "",
  };
}

export function CreateScenarioPage() {
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [title, setTitle] = useState("");
  const [domain, setDomain] = useState<CorporateDomain>("BANKING");
  const [description, setDescription] = useState("");
  const [scenarioText, setScenarioText] = useState("");
  const [questions, setQuestions] = useState<DraftQuestion[]>([emptyQuestion()]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function updateQuestion(index: number, patch: Partial<DraftQuestion>) {
    setQuestions((prev) => prev.map((q, i) => (i === index ? { ...q, ...patch } : q)));
  }

  function updateOption(qIndex: number, oIndex: number, value: string) {
    setQuestions((prev) =>
      prev.map((q, i) =>
        i === qIndex ? { ...q, options: q.options.map((o, oi) => (oi === oIndex ? value : o)) } : q
      )
    );
  }

  function addQuestion() {
    setQuestions((prev) => [...prev, emptyQuestion()]);
  }

  function removeQuestion(index: number) {
    setQuestions((prev) => prev.filter((_, i) => i !== index));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);

    if (!title.trim() || !scenarioText.trim() || questions.length === 0) {
      setError("Please fill in the title, scenario narrative, and at least one question.");
      return;
    }
    for (const q of questions) {
      if (!q.question_text.trim() || !q.explanation.trim() || !q.concept.trim()) {
        setError("Every question needs text, an explanation, and a concept.");
        return;
      }
    }

    setIsSubmitting(true);
    try {
      const scenario = await createScenario({
        title: title.trim(),
        domain,
        description: description.trim(),
        scenario: scenarioText.trim(),
        learning_objectives: [],
        decision_points: [],
        questions,
      });
      showToast(`"${scenario.title}" created successfully!`, "success");
      navigate(`/trainer/scenarios/${scenario.id}`);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-6">
      <div>
        <h1 className="font-display text-2xl font-bold">Create Training Scenario</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Build a scenario-based corporate training module.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-5">
        {error && (
          <div className="px-4 py-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            {error}
          </div>
        )}

        <div className="gv-panel p-5 flex flex-col gap-4">
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">Title</label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
              placeholder="Compliance Review Simulation"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">Domain</label>
            <select
              value={domain}
              onChange={(e) => setDomain(e.target.value as CorporateDomain)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
            >
              {domains.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
              Description
            </label>
            <input
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
              placeholder="A short one-line description"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
              Scenario Narrative
            </label>
            <textarea
              value={scenarioText}
              onChange={(e) => setScenarioText(e.target.value)}
              rows={4}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none"
              placeholder="Describe the situation the employee will navigate..."
            />
          </div>
        </div>

        {questions.map((q, qi) => (
          <div key={qi} className="gv-panel p-5 flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-sm">Question {qi + 1}</h3>
              {questions.length > 1 && (
                <button
                  type="button"
                  onClick={() => removeQuestion(qi)}
                  className="text-xs text-[var(--color-neon-red)]"
                >
                  Remove
                </button>
              )}
            </div>
            <input
              value={q.question_text}
              onChange={(e) => updateQuestion(qi, { question_text: e.target.value })}
              placeholder="Question text"
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm"
            />
            {q.options.map((opt, oi) => (
              <input
                key={oi}
                value={opt}
                onChange={(e) => updateOption(qi, oi, e.target.value)}
                className="gv-input w-full px-3.5 py-2 rounded-lg text-sm"
              />
            ))}
            <div className="flex gap-3">
              <select
                value={q.correct_answer}
                onChange={(e) => updateQuestion(qi, { correct_answer: e.target.value })}
                className="gv-input px-3 py-2 rounded-lg text-sm"
              >
                {["A", "B", "C", "D"].map((l) => (
                  <option key={l} value={l}>
                    Correct: {l}
                  </option>
                ))}
              </select>
              <input
                value={q.concept}
                onChange={(e) => updateQuestion(qi, { concept: e.target.value })}
                placeholder="Concept tag"
                className="gv-input flex-1 px-3.5 py-2 rounded-lg text-sm"
              />
            </div>
            <textarea
              value={q.explanation}
              onChange={(e) => updateQuestion(qi, { explanation: e.target.value })}
              placeholder="Explanation shown after answering"
              rows={2}
              className="gv-input w-full px-3.5 py-2.5 rounded-lg text-sm resize-none"
            />
          </div>
        ))}

        <button
          type="button"
          onClick={addQuestion}
          className="gv-btn-secondary px-4 py-2.5 rounded-lg text-sm self-start"
        >
          + Add Question
        </button>

        <Button type="submit" isLoading={isSubmitting} size="lg">
          Create Scenario
        </Button>
      </form>
    </div>
  );
}
