import apiClient from "./client";
import type {
  AnswerResponse,
  ChapterOut,
  FinalChallenge,
  GameGenerateResponse,
  GameListItem,
  GameOut,
} from "../types/api";

export interface GenerateGamePayload {
  prompt: string;
  difficulty?: string;
  domain?: string;
}

export async function generateGame(
  payload: GenerateGamePayload
): Promise<GameGenerateResponse> {
  const { data } = await apiClient.post<GameGenerateResponse>(
    "/api/games/generate",
    payload
  );
  return data;
}

export async function listGames(mineOnly = false): Promise<GameListItem[]> {
  const { data } = await apiClient.get<GameListItem[]>("/api/games", {
    params: { mine_only: mineOnly },
  });
  return data;
}

export async function getGame(gameId: string): Promise<GameOut> {
  const { data } = await apiClient.get<GameOut>(`/api/games/${gameId}`);
  return data;
}

export async function listChapters(gameId: string): Promise<ChapterOut[]> {
  const { data } = await apiClient.get<ChapterOut[]>(
    `/api/games/${gameId}/chapters`
  );
  return data;
}

export async function getChapter(
  gameId: string,
  chapterId: string
): Promise<ChapterOut> {
  const { data } = await apiClient.get<ChapterOut>(
    `/api/games/${gameId}/chapters/${chapterId}`
  );
  return data;
}

export async function submitChapterAnswer(
  gameId: string,
  chapterId: string,
  questionId: string,
  answer: string
): Promise<AnswerResponse> {
  const { data } = await apiClient.post<AnswerResponse>(
    `/api/games/${gameId}/chapters/${chapterId}/answer`,
    { question_id: questionId, answer }
  );
  return data;
}

export async function getFinalChallenge(
  gameId: string
): Promise<FinalChallenge> {
  const { data } = await apiClient.get<FinalChallenge>(
    `/api/games/${gameId}/final-challenge`
  );
  return data;
}

export async function submitFinalChallengeAnswer(
  gameId: string,
  questionId: string,
  answer: string
): Promise<AnswerResponse> {
  const { data } = await apiClient.post<AnswerResponse>(
    `/api/games/${gameId}/final-challenge/answer`,
    { question_id: questionId, answer }
  );
  return data;
}
