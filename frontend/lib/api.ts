import { getToken } from "@/lib/auth";
import type {
  ChatResponse,
  DashboardSummary,
  DocumentDetail,
  DocumentSummary,
  ReviewTask,
  User
} from "@/lib/types";

const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

type RequestOptions = RequestInit & {
  auth?: boolean;
};

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const token = getToken();
  if (options.auth !== false && token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${baseUrl}${path}`, {
    ...options,
    headers,
    cache: "no-store"
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(typeof body.detail === "string" ? body.detail : "Request failed");
  }

  return response.json() as Promise<T>;
}

export const api = {
  register: (payload: { email: string; full_name: string; password: string }) =>
    request<User>("/auth/register", { method: "POST", body: JSON.stringify(payload), auth: false }),

  login: (payload: { email: string; password: string }) =>
    request<{ access_token: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
      auth: false
    }),

  me: () => request<User>("/auth/me"),

  dashboard: () => request<DashboardSummary>("/dashboard/summary"),

  documents: () => request<DocumentSummary[]>("/documents"),

  document: (id: string) => request<DocumentDetail>(`/documents/${id}`),

  uploadDocument: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<DocumentSummary>("/documents", { method: "POST", body: form });
  },

  processDocument: (id: string) => request<{ id: string; status: string }>(`/documents/${id}/process`, { method: "POST" }),

  reviewTasks: () => request<ReviewTask[]>("/review/tasks"),

  approveTask: (id: string, comment?: string) =>
    request<ReviewTask>(`/review/tasks/${id}/approve`, {
      method: "POST",
      body: JSON.stringify({ comment: comment ?? null })
    }),

  rejectTask: (id: string, comment?: string) =>
    request<ReviewTask>(`/review/tasks/${id}/reject`, {
      method: "POST",
      body: JSON.stringify({ comment: comment ?? null })
    }),

  chat: (payload: { message: string; conversation_id?: string | null; document_id?: string | null }) =>
    request<ChatResponse>("/chat", { method: "POST", body: JSON.stringify(payload) })
};
