import apiClient from "./client";
import type {
  CorporateAnswerResponse,
  CorporateDomain,
  CorporateScenarioOut,
} from "../types/api";

export interface CreateScenarioPayload {
  title: string;
  domain: CorporateDomain;
  description?: string;
  learning_objectives?: string[];
  scenario?: string;
  decision_points?: { title: string; description: string }[];
  questions?: {
    question_text: string;
    options: string[];
    correct_answer: string;
    explanation: string;
    concept: string;
  }[];
}

export async function createScenario(
  payload: CreateScenarioPayload
): Promise<CorporateScenarioOut> {
  const { data } = await apiClient.post<CorporateScenarioOut>(
    "/api/corporate/scenarios",
    payload
  );
  return data;
}

export async function listScenarios(): Promise<CorporateScenarioOut[]> {
  const { data } = await apiClient.get<CorporateScenarioOut[]>(
    "/api/corporate/scenarios"
  );
  return data;
}

export async function getScenario(
  scenarioId: string
): Promise<CorporateScenarioOut> {
  const { data } = await apiClient.get<CorporateScenarioOut>(
    `/api/corporate/scenarios/${scenarioId}`
  );
  return data;
}

export async function answerScenarioQuestion(
  scenarioId: string,
  questionId: string,
  answer: string
): Promise<CorporateAnswerResponse> {
  const { data } = await apiClient.post<CorporateAnswerResponse>(
    `/api/corporate/scenarios/${scenarioId}/answer`,
    { question_id: questionId, answer }
  );
  return data;
}

export async function verifyScenario(
  scenarioId: string,
  decision: "verify" | "reject",
  feedback = ""
): Promise<CorporateScenarioOut> {
  const { data } = await apiClient.post<CorporateScenarioOut>(
    `/api/corporate/scenarios/${scenarioId}/verify`,
    { decision, feedback }
  );
  return data;
}

export async function getEmployeeProgress(employeeId: string) {
  const { data } = await apiClient.get(
    `/api/corporate/employees/${employeeId}/progress`
  );
  return data;
}

export async function getCorporateAnalytics() {
  const { data } = await apiClient.get("/api/corporate/analytics");
  return data;
}
