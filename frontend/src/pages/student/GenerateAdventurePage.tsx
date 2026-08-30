import { useState, useEffect, type FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { generateGame } from "../../api/games";
import { extractErrorMessage } from "../../api/client";
import { Button } from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";

const suggestedPrompts = [
  "Teach me Python Loops",
  "Teach me Cybersecurity",
  "Teach me Machine Learning",
  "Teach me Photosynthesis",
  "Teach me Data Structures",
  "Teach me Probability",
];

const generationSteps = [
  "Understanding your topic...",
  "Designing the adventure...",
  "Creating challenges...",
  "Preparing your world...",
];

export function GenerateAdventurePage() {
  const [searchParams] = useSearchParams();
  const [prompt, setPrompt] = useState(searchParams.get("prompt") || "");
  const [difficulty, setDifficulty] = useState(searchParams.get("difficulty") || "beginner");
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationStep, setGenerationStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const { showToast } = useToast();

  useEffect(() => {
    if (!isGenerating) {
      setGenerationStep(0);
      return;
    }
    const interval = setInterval(() => {
      setGenerationStep((step) => (step + 1) % generationSteps.length);
    }, 1800);
    return () => clearInterval(interval);
  }, [isGenerating]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!prompt.trim()) return;
    setError(null);
    setIsGenerating(true);
    try {
      const result = await generateGame({
        prompt: prompt.trim(),
        difficulty,
        domain: "education",
      });
      showToast(`"${result.title}" is ready to play!`, "success");
      navigate(`/student/adventures/${result.game_id}`);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setIsGenerating(false);
    }
  }

  if (isGenerating) {
    return (
      <div className="max-w-xl mx-auto py-16 px-4 text-center">
        <div className="gv-panel gv-panel-glow p-8 sm:p-12 flex flex-col items-center justify-center min-h-[350px]">
          {/* Animated Glowing Ring */}
          <div className="relative mb-8 w-20 h-20">
            <div className="absolute inset-0 rounded-full border-4 border-[var(--color-neon-violet)]/20 animate-ping" />
            <div className="absolute inset-0 rounded-full border-4 border-t-[var(--color-neon-violet)] border-r-[var(--color-neon-cyan)] border-b-transparent border-l-transparent animate-spin" />
            <div className="absolute inset-2 rounded-full bg-[var(--color-void-950)] flex items-center justify-center">
              <span className="text-xl">🪄</span>
            </div>
          </div>

          <h2 className="font-display text-2xl font-bold mb-3 text-white">
            Forging Your Adventure
          </h2>
          <p className="text-[var(--color-neon-cyan-bright)] font-mono text-sm tracking-wider uppercase mb-8 animate-pulse">
            {generationSteps[generationStep]}
          </p>

          {/* Staggered progress steps visual */}
          <div className="w-full max-w-xs flex flex-col gap-3 text-left">
            {generationSteps.map((step, idx) => {
              const isActive = idx === generationStep;
              const isPast = idx < generationStep;
              return (
                <div
                  key={step}
                  className={`flex items-center gap-3 transition-all duration-300 ${
                    isActive ? "scale-105" : "opacity-40"
                  }`}
                >
                  <div
                    className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold border transition-colors ${
                      isPast
                        ? "bg-[var(--color-neon-green)]/20 border-[var(--color-neon-green)] text-[var(--color-neon-green-bright)]"
                        : isActive
                        ? "bg-[var(--color-neon-violet)]/20 border-[var(--color-neon-violet)] text-[var(--color-neon-violet-bright)]"
                        : "border-white/10 text-white/30"
                    }`}
                  >
                    {isPast ? "✓" : idx + 1}
                  </div>
                  <span className={`text-xs ${isActive ? "text-white font-medium" : "text-white/60"}`}>
                    {step}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto py-8">
      <div className="text-center mb-8">
        <h1 className="font-display text-3xl font-bold mb-2">
          What do you want to <span className="gv-text-gradient">learn</span>?
        </h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Enter any topic and GameVerse AI will build you a complete adventure —
          story, video, chapters, and challenges.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="gv-panel gv-panel-glow p-6 flex flex-col gap-4">
        {error && (
          <div className="px-4 py-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            {error}
          </div>
        )}

        <div>
          <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-1.5">
            Your prompt
          </label>
          <input
            autoFocus
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Teach me Machine Learning"
            className="gv-input w-full px-4 py-3 rounded-lg text-base"
            disabled={isGenerating}
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-[var(--color-text-secondary)] mb-2">
            Difficulty
          </label>
          <div className="flex gap-2">
            {["beginner", "intermediate", "advanced"].map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDifficulty(d)}
                disabled={isGenerating}
                className={`px-4 py-2 rounded-lg text-sm capitalize transition-colors ${
                  difficulty === d
                    ? "bg-[var(--color-neon-violet)]/20 border border-[var(--color-neon-violet)] text-[var(--color-neon-violet-bright)]"
                    : "border border-[var(--color-border-subtle)] text-[var(--color-text-secondary)] hover:border-[var(--color-border-strong)]"
                }`}
              >
                {d}
              </button>
            ))}
          </div>
        </div>

        <Button type="submit" isLoading={isGenerating} size="lg" className="w-full mt-2">
          Generate Adventure
        </Button>
      </form>

      <div className="mt-6">
        <p className="text-xs text-[var(--color-text-muted)] mb-2 text-center">
          Or try one of these
        </p>
        <div className="flex flex-wrap justify-center gap-2">
          {suggestedPrompts.map((p) => (
            <button
              key={p}
              onClick={() => setPrompt(p)}
              disabled={isGenerating}
              className="text-xs px-3 py-1.5 rounded-full bg-white/5 border border-white/10 hover:border-[var(--color-neon-violet)] transition-colors"
            >
              {p}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
