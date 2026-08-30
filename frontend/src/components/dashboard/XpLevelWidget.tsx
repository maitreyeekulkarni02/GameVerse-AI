import type { LevelInfo } from "../../types/api";
import { ProgressBar } from "../ui";

export function XpLevelWidget({ level }: { level: LevelInfo }) {
  return (
    <div className="gv-panel gv-panel-glow p-5">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-[var(--color-neon-violet)] to-[var(--color-neon-cyan)] flex items-center justify-center font-display font-bold text-lg">
            {level.level}
          </div>
          <div>
            <div className="text-sm font-semibold">Level {level.level}</div>
            <div className="text-xs text-[var(--color-text-muted)]">
              {level.current_xp} XP total
            </div>
          </div>
        </div>
        <div className="text-xs text-[var(--color-text-secondary)] text-right">
          {level.xp_for_next_level - level.current_xp} XP to next level
        </div>
      </div>
      <ProgressBar value={level.progress_percentage} />
    </div>
  );
}
