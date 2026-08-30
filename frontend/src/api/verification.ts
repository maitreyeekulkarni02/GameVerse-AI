import apiClient from "./client";
import type { GameListItem, GameOut, VerificationOut } from "../types/api";

export interface VerificationPayload {
  decision: "verify" | "reject";
  feedback?: string;
  compatibility_score?: number;
}

export async function verifyGame(
  gameId: string,
  payload: VerificationPayload
): Promise<VerificationOut> {
  const { data } = await apiClient.post<VerificationOut>(
    `/api/games/${gameId}/verify`,
    payload
  );
  return data;
}

export async function rejectGame(
  gameId: string,
  payload: VerificationPayload
): Promise<VerificationOut> {
  const { data } = await apiClient.post<VerificationOut>(
    `/api/games/${gameId}/reject`,
    payload
  );
  return data;
}

export async function listTeacherGames(
  statusFilter?: string
): Promise<GameListItem[]> {
  const { data } = await apiClient.get<GameListItem[]>("/api/teachers/games", {
    params: statusFilter ? { status_filter: statusFilter } : undefined,
  });
  return data;
}

export async function getTeacherGame(gameId: string): Promise<GameOut> {
  const { data } = await apiClient.get<GameOut>(
    `/api/teachers/games/${gameId}`
  );
  return data;
}
