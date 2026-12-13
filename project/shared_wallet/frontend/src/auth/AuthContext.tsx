import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

import { clearToken, getToken, setToken, setUnauthorizedHandler } from "../api/client";
import { api } from "../api/endpoints";
import type { User } from "../api/types";

interface AuthState {
  user: User | null;
  // true while we check a saved token at start-up
  checking: boolean;
  // true when the backend rejected our token, so the log-in page can say why you're there
  expired: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  setUser: (user: User) => void;
}

// a context lets any component read the logged-in user without passing it down by hand (react doc 05 sections 1 and 2)
const AuthContext = createContext<AuthState | null>(null);

// wraps the app and holds who is logged in (react doc 05 section 3)
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(getToken() !== null);
  const [expired, setExpired] = useState(false);

  useEffect(() => {
    // a rejected token anywhere: forget it and the user; RequireAuth then sends you to log in (doc 1 section 17)
    setUnauthorizedHandler(() => {
      clearToken();
      setUser(null);
      setExpired(true);
    });
    // at start-up: if a token was saved, ask the backend who it belongs to
    if (getToken() === null) return;
    api.me().then(setUser).catch(() => undefined).finally(() => setChecking(false));
  }, []);

  const login = async (username: string, password: string) => {
    const { access_token } = await api.login(username, password);
    setToken(access_token);
    setUser(await api.me());
    setExpired(false);
  };

  const logout = () => {
    clearToken();
    setUser(null);
    setExpired(false);
  };

  return <AuthContext.Provider value={{ user, checking, expired, login, logout, setUser }}>{children}</AuthContext.Provider>;
}

// the hook every component uses to read the auth state (react doc 05 section 4)
export function useAuth(): AuthState {
  const state = useContext(AuthContext);
  if (state === null) throw new Error("useAuth must be used inside <AuthProvider>");
  return state;
}
