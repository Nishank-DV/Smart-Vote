export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export type ApiErrorKind = "network" | "http" | "parse";

export class ApiError extends Error {
  kind: ApiErrorKind;
  status?: number;

  constructor(message: string, kind: ApiErrorKind, status?: number) {
    super(message);
    this.name = "ApiError";
    this.kind = kind;
    this.status = status;
  }
}

interface RequestOptions extends RequestInit {
  token?: string | null;
}

const formatErrorDetail = (detail: unknown): string => {
  if (typeof detail === "string" && detail.trim().length > 0) {
    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    const first = detail[0] as { loc?: unknown; msg?: unknown };
    const location = Array.isArray(first?.loc) ? first.loc.join(".") : "request";
    const message = typeof first?.msg === "string" ? first.msg : "Validation failed.";
    return `${location}: ${message}`;
  }

  return "Request failed";
};

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { token, headers, ...rest } = options;

  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(headers ?? {}),
      },
    });
  } catch (error) {
    throw new ApiError(
      `Unable to reach the ChainVote backend at ${API_BASE_URL}. Check that the API server is running and that the configured API URL is reachable.`,
      "network"
    );
  }

  if (!response.ok) {
    let detail = "Request failed";
    try {
      const payload = (await response.json()) as { detail?: unknown };
      detail = formatErrorDetail(payload.detail);
    } catch {
      detail = response.statusText || detail;
    }
    throw new ApiError(detail, "http", response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  try {
    return (await response.json()) as T;
  } catch {
    throw new ApiError("The backend returned an invalid response.", "parse", response.status);
  }
}
