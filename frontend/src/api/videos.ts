import apiClient from "./client";
import type { VideoOut } from "../types/api";

export async function getGameVideo(gameId: string): Promise<VideoOut> {
  const { data } = await apiClient.get<VideoOut>(`/api/games/${gameId}/video`);
  return data;
}

export async function regenerateVideo(gameId: string): Promise<VideoOut> {
  const { data } = await apiClient.post<VideoOut>(
    `/api/videos/generate/${gameId}`
  );
  return data;
}

export async function getVideoById(videoId: string): Promise<VideoOut> {
  const { data } = await apiClient.get<VideoOut>(`/api/videos/${videoId}`);
  return data;
}
