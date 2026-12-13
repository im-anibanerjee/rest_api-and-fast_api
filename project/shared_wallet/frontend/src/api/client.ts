// every request to the backend goes through request() below (react doc 06 section 1)

// where the backend runs; a .env file can change it (react doc 07 section 5)
export const API_URL: string = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
// the same address with ws:// instead of http:// for websockets
export const WS_URL = API_URL.replace(/^http/, "ws");

const TOKEN_KEY = "shared_wallet_token";

// the jwt lives in localStorage so a page refresh doesn't log you out (react doc 06 section 2)
export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

// an error the backend sent back: {"error": code, "detail": message} (react doc 06 section 3)
export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

// set by the auth provider: what to do when the token is rejected
let onUnauthorized: () => void = () => {};

export function setUnauthorizedHandler(handler: () => void): void {
  onUnauthorized = handler;
}

type Body = object | FormData | URLSearchParams | undefined;

// sends one request with the token, turns the json answer into T, or throws ApiError
// withToken is false only for logging in, so a wrong password can't look like an expired session
export async function request<T>(method: string, path: string, body?: Body, withToken = true): Promise<T> {
  const headers: Record<string, string> = {};
  const token = withToken ? getToken() : null;
  if (token) headers.Authorization = `Bearer ${token}`;
  let payload: BodyInit | undefined;
  if (body instanceof FormData || body instanceof URLSearchParams) {
    // the browser sets the right content-type (multipart or form) itself
    payload = body;
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  let response: Response;
  try {
    response = await fetch(API_URL + path, { method, headers, body: payload });
  } catch {
    throw new ApiError(0, "network", "Can't reach the server. Is the backend running?");
  }
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && token) onUnauthorized();
    throw new ApiError(response.status, data?.error ?? "error", data?.detail ?? response.statusText);
  }
  return data as T;
}

// turns {a: 1, b: undefined} into "?a=1", skipping empty values
export function query(params: Record<string, string | number | boolean | undefined | null>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== "" && value !== false) search.set(key, String(value));
  }
  const text = search.toString();
  return text ? `?${text}` : "";
}
