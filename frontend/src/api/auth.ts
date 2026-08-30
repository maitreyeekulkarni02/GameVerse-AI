import apiClient, { setToken, clearToken } from "./client";
import type { TokenResponse, User, UserRole } from "../types/api";

export interface RegisterPayload {
  name: string;
  email: string;
  password: string;
  role: UserRole;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export async function register(payload: RegisterPayload): Promise<TokenResponse> {
  const { data } = await apiClient.post<TokenResponse>(
    "/api/auth/register",
    payload
  );
  setToken(data.access_token);
  return data;
}

export async function login(payload: LoginPayload): Promise<TokenResponse> {
  const { data } = await apiClient.post<TokenResponse>(
    "/api/auth/login",
    payload
  );
  setToken(data.access_token);
  return data;
}

export async function fetchMe(): Promise<User> {
  const { data } = await apiClient.get<User>("/api/auth/me");
  return data;
}

export function logout(): void {
  clearToken();
}
