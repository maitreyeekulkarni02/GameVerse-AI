import apiClient from "./client";
import type {
  ClassAnalytics,
  CorporateDashboardEmployee,
  CorporateDashboardTrainer,
  StudentDashboard,
  TeacherDashboard,
} from "../types/api";

export async function getStudentDashboard(): Promise<StudentDashboard> {
  const { data } = await apiClient.get<StudentDashboard>(
    "/api/dashboard/student"
  );
  return data;
}

export async function getTeacherDashboard(): Promise<TeacherDashboard> {
  const { data } = await apiClient.get<TeacherDashboard>(
    "/api/dashboard/teacher"
  );
  return data;
}

export async function getCorporateDashboard(): Promise<
  CorporateDashboardEmployee | CorporateDashboardTrainer
> {
  const { data } = await apiClient.get("/api/dashboard/corporate");
  return data;
}

export async function getClassAnalytics(): Promise<ClassAnalytics> {
  const { data } = await apiClient.get<ClassAnalytics>("/api/analytics/class");
  return data;
}

export async function getGameAnalytics(gameId: string) {
  const { data } = await apiClient.get(`/api/analytics/games/${gameId}`);
  return data;
}

export async function getStudentAnalytics(studentId: string) {
  const { data } = await apiClient.get(`/api/analytics/students/${studentId}`);
  return data;
}
