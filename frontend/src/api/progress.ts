import apiClient from "./client";
import type { LevelInfo, ProgressOut } from "../types/api";

export async function getMyProgress(): Promise<ProgressOut[]> {
  const { data } = await apiClient.get<ProgressOut[]>("/api/progress/me");
  return data;
}

export async function getGameProgress(gameId: string): Promise<ProgressOut> {
  const { data } = await apiClient.get<ProgressOut>(
    `/api/progress/games/${gameId}`
  );
  return data;
}

export async function getTopicProgress(topic: string): Promise<ProgressOut[]> {
  const { data } = await apiClient.get<ProgressOut[]>(
    `/api/progress/topics/${encodeURIComponent(topic)}`
  );
  return data;
}

export async function getLevel(): Promise<LevelInfo> {
  const { data } = await apiClient.get<LevelInfo>("/api/progress/level");
  return data;
}
