import apiClient from "./client";
import type { User } from "../types/api";

export async function getMyUser(): Promise<User> {
  const { data } = await apiClient.get<User>("/api/users/me");
  return data;
}

export interface UpdateUserPayload {
  name?: string;
  avatar?: string;
}

export async function updateMyUser(payload: UpdateUserPayload): Promise<User> {
  const { data } = await apiClient.patch<User>("/api/users/me", payload);
  return data;
}
