import { useState } from "react";
import type { GameGenerateResponse, GameOut, VideoOut } from "../../types/api";
import { Button } from "../ui/Button";
import { Badge } from "../ui";

interface StoryIntroProps {
  game: GameGenerateResponse | GameOut;
  video: VideoOut;
  onBegin: () => void;
}

export function StoryIntro({ game, video, onBegin }: StoryIntroProps) {
  const [sceneIndex, setSceneIndex] = useState(0);
  const [showPreview, setShowPreview] = useState(false);
  const scene = video.scenes[sceneIndex];
  const isLastScene = sceneIndex === video.scenes.length - 1;

  function nextScene() {
    if (isLastScene) {
      setShowPreview(true);
      return;
    }
    setSceneIndex((i) => i + 1);
  }

  if (showPreview) {
    return (
      <div className="max-w-xl mx-auto py-12 px-4 text-center animate-[fadeIn_0.5s_ease-out]">
        <div className="gv-panel gv-panel-glow p-8 sm:p-12 flex flex-col items-center">
          <div className="mb-4">
            <Badge tone="violet">Story Preview</Badge>
          </div>
          <h1 className="font-display text-3xl font-bold mb-4 tracking-tight text-white">
            {game.title}
          </h1>
          <div className="w-12 h-1 bg-[var(--color-neon-violet)] rounded-full mb-6" />
          <p className="text-[var(--color-text-secondary)] leading-relaxed mb-8 text-sm sm:text-base max-w-md">
            {game.story_preview}
          </p>

          {/* Learning Objectives box */}
          {game.learning_objectives && game.learning_objectives.length > 0 && (
            <div className="w-full bg-[var(--color-void-900)] border border-white/5 p-4 rounded-lg text-left mb-8">
              <span className="text-xs font-semibold text-[var(--color-neon-cyan-bright)] uppercase tracking-wider block mb-2">
                🎯 Core Objectives
              </span>
              <ul className="text-xs text-[var(--color-text-secondary)] flex flex-col gap-2">
                {game.learning_objectives.slice(0, 3).map((obj, i) => (
                  <li key={i} className="flex gap-2 items-start">
                    <span className="text-[var(--color-neon-violet-bright)]">✦</span>
                    <span>{obj}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <Button onClick={onBegin} size="lg" className="w-full sm:w-auto shadow-lg hover:shadow-[var(--color-neon-violet)]/20">
            Begin Adventure →
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto py-8 px-4 animate-[fadeIn_0.5s_ease-out]">
      <div className="text-center mb-6">
        <Badge tone="cyan">Story Intro · Scene {sceneIndex + 1}/{video.scenes.length}</Badge>
      </div>

      <div
        className="gv-panel gv-panel-glow p-8 sm:p-12 mb-6 min-h-[300px] flex flex-col justify-center items-center text-center transition-all duration-300 relative overflow-hidden"
        key={sceneIndex}
      >
        {/* Futuristic background grid lines overlay */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.01)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.01)_1px,transparent_1px)] bg-[size:24px_24px] pointer-events-none opacity-40" />

        <p className="text-xs uppercase tracking-widest text-[var(--color-neon-cyan-bright)] mb-4 font-mono font-bold z-10">
          {scene.concept.replace(/_/g, " ")}
        </p>
        <p className="text-[var(--color-text-secondary)] text-xs sm:text-sm italic mb-6 max-w-md leading-relaxed z-10 border-l border-r border-white/5 px-4 py-1 bg-white/[0.01] rounded-md">
          {scene.visual_description}
        </p>
        <p className="text-base sm:text-lg font-medium leading-relaxed max-w-lg text-white z-10 px-2">
          "{scene.narration}"
        </p>
      </div>

      <div className="flex items-center justify-between">
        <button
          onClick={() => setSceneIndex((i) => Math.max(0, i - 1))}
          disabled={sceneIndex === 0}
          className="text-sm font-medium text-[var(--color-text-secondary)] hover:text-white disabled:opacity-20 disabled:hover:text-[var(--color-text-secondary)] transition-colors"
        >
          ← Back
        </button>
        <div className="flex gap-2">
          {video.scenes.map((_, i) => (
            <div
              key={i}
              className={`h-1.5 rounded-full transition-all duration-300 ${
                i === sceneIndex ? "w-6 bg-[var(--color-neon-violet)]" : "w-1.5 bg-white/10"
              }`}
            />
          ))}
        </div>
        <Button onClick={nextScene} size="sm">
          {isLastScene ? "Continue" : "Next"}
        </Button>
      </div>
    </div>
  );
}
