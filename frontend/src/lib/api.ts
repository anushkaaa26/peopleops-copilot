import type { UserRole } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function apiFetch<T>(
  path: string,
  role: UserRole,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE}${path}`;
  const isFormData = typeof FormData !== "undefined" && options.body instanceof FormData;
  const headers: Record<string, string> = {
    "X-User-Role": role,
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    ...(options.headers as Record<string, string> | undefined),
  };

  const res = await fetch(url, {
    ...options,
    headers,
    cache: "no-store",
  });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    const rawText = await res.text();
    if (rawText) {
      try {
        const errJson = JSON.parse(rawText);
        detail = errJson.detail || JSON.stringify(errJson);
      } catch {
        detail = rawText;
      }
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}
