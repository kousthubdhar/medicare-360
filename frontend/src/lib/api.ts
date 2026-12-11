import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";

// The access token lives only in memory (not localStorage) so XSS cannot steal a long-lived credential.
// The refresh token is an httpOnly cookie that JavaScript cannot read.
let accessToken: string | null = null;
export const setAccessToken = (token: string | null) => {
  accessToken = token;
};

let onSessionLost: (() => void) | null = null;
export const setSessionLostHandler = (fn: () => void) => {
  onSessionLost = fn;
};

export const api = axios.create({ baseURL: "/api/v1", withCredentials: true });

api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`;
  return config;
});

let refreshing: Promise<string | null> | null = null;

export async function refreshAccessToken(): Promise<string | null> {
  try {
    const res = await axios.post("/api/v1/auth/refresh", null, { withCredentials: true });
    setAccessToken(res.data.access_token);
    return res.data.access_token as string;
  } catch {
    setAccessToken(null);
    return null;
  }
}

// On a 401, try ONE silent refresh, then replay the original request.
api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const original = error.config as (InternalAxiosRequestConfig & { _retried?: boolean }) | undefined;
    const isAuthCall = original?.url?.startsWith("/auth/login") || original?.url?.startsWith("/auth/refresh");
    if (error.response?.status === 401 && original && !original._retried && !isAuthCall) {
      original._retried = true;
      refreshing ??= refreshAccessToken().finally(() => {
        refreshing = null;
      });
      const token = await refreshing;
      if (token) {
        original.headers.Authorization = `Bearer ${token}`;
        return api(original);
      }
      onSessionLost?.();
    }
    return Promise.reject(error);
  }
);

/** Turn any API error into a human-readable string for toasts / forms. */
export function errorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((d) => String(d.msg).replace(/^Value error, /, "")).join(". ");
    if (!err.response) return "Cannot reach the server. Is the backend running?";
  }
  return "Something went wrong. Please try again.";
}
