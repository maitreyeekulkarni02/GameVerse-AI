import Phaser from "phaser";
import type { ChapterOut } from "../../types/api";

export const gameEvents = new Phaser.Events.EventEmitter();

export const GameEvent = {
  ChapterNodeSelected: "CHAPTER_NODE_SELECTED",
  MinigameComplete: "MINIGAME_COMPLETE",
  ReturnToWorldMap: "RETURN_TO_WORLD_MAP",
  FinalChallengeReady: "FINAL_CHALLENGE_READY",

  LoadWorld: "LOAD_WORLD",
  CheckpointCorrect: "CHECKPOINT_CORRECT",
  CheckpointIncorrect: "CHECKPOINT_INCORRECT",
  XpUpdate: "XP_UPDATE",
  WorldTransform: "WORLD_TRANSFORM",
  ChapterUnlocked: "CHAPTER_UNLOCKED",
  GameCompleted: "GAME_COMPLETED",
} as const;

export interface LoadWorldPayload {
  worldName: string;
  topic: string;
  chapters: ChapterOut[];
}

export interface ChapterNodeSelectedPayload {
  chapter: ChapterOut;
}

export interface MinigameCompletePayload {
  chapterId: string;
}

export interface CheckpointCorrectPayload {
  explanation?: string;
  xpEarned?: number;
  masteryChange?: number;
  confidenceChange?: number;
  chapterCompleted: boolean;
  nextChapterUnlocked: boolean;
}

export interface CheckpointIncorrectPayload {
  explanation: string;
  hint: string | null;
  easierRetryAvailable: boolean;
}

export interface XpUpdatePayload {
  xpEarned: number;
  newPlayerLevel: number;
  leveledUp: boolean;
}

export interface WorldTransformPayload {
  code: string;
}

export interface ChapterUnlockedPayload {
  nextStory: string | null;
  chapterId?: string;
}

export interface GameCompletedPayload {
  endingScene: string | null;
  finalLevel: number;
  leveledUp: boolean;
  leaderboardPosition: number;
}
