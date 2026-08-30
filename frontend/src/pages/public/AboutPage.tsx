import { Link } from "react-router-dom";
import { Card } from "../../components/ui";

const steps = [
  { step: "01", title: "Enter a Prompt", desc: "Type any topic — \"Teach me Cybersecurity\" — and GameVerse AI generates a complete adventure." },
  { step: "02", title: "Watch the Story", desc: "A short story-style explainer video sets the scene before gameplay begins." },
  { step: "03", title: "Play the Chapters", desc: "Explore, collect, and solve puzzles across 5 chapters, each built around a core concept." },
  { step: "04", title: "Answer Checkpoints", desc: "Each chapter ends with a question. Correct answers earn XP, boost mastery and confidence, and unlock the next chapter." },
  { step: "05", title: "Face the Final Challenge", desc: "Prove mastery across the whole topic in a climactic final challenge for bonus XP." },
  { step: "06", title: "Level Up & Compete", desc: "Track your level, earn achievements, and climb the global leaderboard." },
];

export function AboutPage() {
  return (
    <div className="flex flex-col gap-16 py-8">
      <section className="text-center">
        <h1 className="font-display text-4xl font-bold mb-4">
          How <span className="gv-text-gradient">GameVerse AI</span> Works
        </h1>
        <p className="text-[var(--color-text-secondary)] max-w-2xl mx-auto">
          One prompt becomes a complete learning adventure — story, gameplay,
          questions, and progression, all generated automatically and playable
          instantly, entirely offline in demo mode.
        </p>
      </section>

      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        {steps.map((s) => (
          <Card key={s.step}>
            <div className="text-[var(--color-neon-violet-bright)] font-display font-bold text-2xl mb-2">
              {s.step}
            </div>
            <h3 className="font-semibold mb-1.5">{s.title}</h3>
            <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
              {s.desc}
            </p>
          </Card>
        ))}
      </section>

      <section className="text-center">
        <Link to="/register" className="gv-btn-primary px-8 py-3.5 rounded-xl inline-block">
          Create Your Free Account
        </Link>
      </section>
    </div>
  );
}
