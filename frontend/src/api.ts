import type { AcademicItem, GoogleLoginResponse, SourceEmailDetail, SyncSummary } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const message = body?.detail ?? `Request failed with status ${response.status}`;
    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export function getGoogleLoginStatus(): Promise<GoogleLoginResponse> {
  return request<GoogleLoginResponse>("/api/auth/google/login");
}

export function syncMockEmails(): Promise<SyncSummary> {
  return request<SyncSummary>("/api/dev/sync-mock", { method: "POST" });
}

export function syncRealEmails(): Promise<SyncSummary> {
  return request<SyncSummary>("/api/sync", { method: "POST" });
}

export function getAcademicItems(): Promise<AcademicItem[]> {
  return request<AcademicItem[]>("/api/items");
}

export function getSourceEmail(messageId: string): Promise<SourceEmailDetail> {
  return request<SourceEmailDetail>(`/api/source-emails/${encodeURIComponent(messageId)}`);
}
