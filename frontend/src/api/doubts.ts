import apiClient from "./client";
import type { DoubtOut, MentorExplainResponse } from "../types/api";

export interface CreateDoubtPayload {
  game_id?: string | null;
  chapter_id?: string | null;
  question_id?: string | null;
  message: string;
}

export async function submitDoubt(
  payload: CreateDoubtPayload
): Promise<DoubtOut> {
  const { data } = await apiClient.post<DoubtOut>("/api/doubts", payload);
  return data;
}

export async function getMyDoubts(): Promise<DoubtOut[]> {
  const { data } = await apiClient.get<DoubtOut[]>("/api/doubts/me");
  return data;
}

export async function answerDoubt(
  doubtId: string,
  answer: string
): Promise<DoubtOut> {
  const { data } = await apiClient.post<DoubtOut>(
    `/api/doubts/${doubtId}/answer`,
    { answer }
  );
  return data;
}

export async function getTeacherDoubts(
  openOnly = false
): Promise<DoubtOut[]> {
  const { data } = await apiClient.get<DoubtOut[]>("/api/teachers/doubts", {
    params: { open_only: openOnly },
  });
  return data;
}

export interface MentorExplainPayload {
  game_id: string;
  chapter_id?: string | null;
  question_id?: string | null;
  message: string;
}

export async function askMentor(
  payload: MentorExplainPayload
): Promise<MentorExplainResponse> {
  const { data } = await apiClient.post<MentorExplainResponse>(
    "/api/mentor/explain",
    payload
  );
  return data;
}
