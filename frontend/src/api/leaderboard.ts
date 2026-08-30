import apiClient from "./client";
import type {
  Achievement,
  LeaderboardEntry,
  MyLeaderboardPosition,
} from "../types/api";

export async function getLeaderboard(): Promise<LeaderboardEntry[]> {
  const { data } = await apiClient.get<{ entries: LeaderboardEntry[] }>(
    "/api/leaderboard"
  );
  return data.entries;
}

export async function getMyLeaderboardPosition(): Promise<MyLeaderboardPosition> {
  const { data } = await apiClient.get<MyLeaderboardPosition>(
    "/api/leaderboard/me"
  );
  return data;
}

export async function getAchievements(): Promise<Achievement[]> {
  const { data } = await apiClient.get<Achievement[]>("/api/achievements");
  return data;
}
