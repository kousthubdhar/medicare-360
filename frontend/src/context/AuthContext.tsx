import { createContext, useCallback, useContext, useEffect, useMemo, useState, ReactNode } from "react";
import { api, refreshAccessToken, setAccessToken, setSessionLostHandler } from "../lib/api";
import type { User } from "../types";

interface AuthState {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthState | undefined>(undefined);

// Module-level so React 18 StrictMode (which runs effects twice in dev) does not rotate the refresh token twice.
let bootstrap: Promise<User | null> | null = null;
function restoreSession(): Promise<User | null> {
  bootstrap ??= (async () => {
    const token = await refreshAccessToken();
    if (!token) return null;
    const res = await api.get<User>("/auth/me");
    return res.data;
  })();
  return bootstrap;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setSessionLostHandler(() => setUser(null));
    restoreSession()
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const res = await api.post("/auth/login", { email, password });
    setAccessToken(res.data.access_token);
    setUser(res.data.user);
    bootstrap = null;
    return res.data.user as User;
  }, []);

  const logout = useCallback(async () => {
    try {
      await api.post("/auth/logout");
    } finally {
      setAccessToken(null);
      setUser(null);
      bootstrap = null;
    }
  }, []);

  const value = useMemo(() => ({ user, loading, login, logout }), [user, loading, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
