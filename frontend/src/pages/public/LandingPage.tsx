import { Link } from "react-router-dom";
import { Card } from "../../components/ui";

const features = [
  {
    icon: "🎬",
    title: "Story-Driven Adventures",
    desc: "Every topic becomes a cinematic story — enter a prompt, get a full adventure with a video-style explainer and chapters.",
  },
  {
    icon: "🕹️",
    title: "Real Gameplay",
    desc: "Explore, collect, solve puzzles, and face a final boss challenge — powered by an integrated Phaser game engine.",
  },
  {
    icon: "📈",
    title: "XP, Levels & Mastery",
    desc: "Correct answers earn XP, boost mastery and confidence, and unlock the next chapter of your journey.",
  },
  {
    icon: "🏆",
    title: "Achievements & Leaderboard",
    desc: "Earn badges for milestones and climb a live leaderboard against other learners.",
  },
  {
    icon: "✅",
    title: "Teacher Verified",
    desc: "Every AI-generated adventure can be reviewed and verified by real teachers and trainers.",
  },
  {
    icon: "🏢",
    title: "Corporate Simulations",
    desc: "Scenario-based training for teams — like our Banking Fraud Detection simulation — with real skill scoring.",
  },
];

export function LandingPage() {
  return (
    <div className="flex flex-col gap-24 relative">
      {/* Glowing Backdrop Blobs */}
      <div className="absolute top-[-50px] left-[15%] w-[320px] h-[320px] rounded-full bg-[var(--color-neon-violet)]/10 blur-[100px] pointer-events-none animate-pulse-glow" />
      <div className="absolute top-[200px] right-[10%] w-[380px] h-[380px] rounded-full bg-[var(--color-neon-cyan)]/5 blur-[120px] pointer-events-none animate-pulse-glow" style={{ animationDelay: "1.2s" }} />

      {/* Hero */}
      <section className="text-center pt-16 pb-6 relative z-10">
        <div className="inline-flex items-center gap-2 gv-badge bg-white/5 border border-white/10 text-[var(--color-text-secondary)] mb-6 transition-all hover:border-[var(--color-neon-violet)]/30 cursor-default">
          <span>✨</span> AI-Powered Gamified Learning
        </div>
        <h1 className="font-display text-5xl sm:text-7xl font-bold tracking-tight mb-6 leading-[1.05]">
          Turn Any Topic Into a{" "}
          <span className="gv-text-gradient">Playable Adventure</span>
        </h1>
        <p className="text-lg sm:text-xl text-[var(--color-text-secondary)] max-w-2xl mx-auto mb-10 leading-relaxed">
          Type a single prompt — <span className="text-[var(--color-text-primary)] font-medium border-b border-[var(--color-neon-cyan)]/30 pb-0.5">"Teach me Python Loops"</span> — and GameVerse AI
          builds a complete story-driven learning adventure: story explainer video, chapters,
          checkpoint challenges, XP, and a final boss battle.
        </p>
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <Link to="/register" className="gv-btn-primary px-8 py-4 rounded-xl text-base w-full sm:w-auto text-center font-display tracking-wide">
            Start Your Adventure
          </Link>
          <Link to="/about" className="gv-btn-secondary px-8 py-4 rounded-xl text-base w-full sm:w-auto text-center font-display tracking-wide">
            How It Works
          </Link>
        </div>
      </section>

      {/* Feature grid */}
      <section className="relative z-10">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {features.map((f) => (
            <Card key={f.title} glow className="transition-all duration-300 hover:scale-[1.02] hover:border-[var(--color-neon-violet)]/30 hover:shadow-glow-violet">
              <div className="text-4xl mb-4 animate-float" style={{ animationDelay: `${Math.random() * 2}s` }}>
                {f.icon}
              </div>
              <h3 className="font-display text-base font-bold text-[var(--color-text-primary)] mb-2">
                {f.title}
              </h3>
              <p className="text-sm text-[var(--color-text-secondary)] leading-relaxed">
                {f.desc}
              </p>
            </Card>
          ))}
        </div>
      </section>

      {/* Role callout */}
      <section className="text-center pb-12 relative z-10">
        <h2 className="font-display text-3xl font-bold mb-4">
          Built for Every Learner
        </h2>
        <p className="text-[var(--color-text-secondary)] max-w-xl mx-auto mb-8 leading-relaxed">
          Students play adventures. Teachers and trainers verify content.
          Corporate teams run simulations. One platform, five roles.
        </p>
        <div className="flex flex-wrap justify-center gap-3 text-sm">
          {["Student", "Teacher", "Trainer", "Corporate", "Admin"].map((r) => (
            <span
              key={r}
              className="px-5 py-2.5 rounded-full bg-white/5 border border-white/10 text-[var(--color-text-secondary)] hover:border-[var(--color-neon-cyan)]/30 hover:bg-white/10 transition-all cursor-default"
            >
              {r}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
