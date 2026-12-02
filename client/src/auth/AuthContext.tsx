import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, setUnauthorizedHandler, tokenStorage } from "../api/client";
import {
  AuthResponseSchema,
  MeResponseSchema,
  type LoginInput,
  type RegisterInput,
  type User,
} from "../schemas/auth";

interface AuthState {
  user: User | null;
  loading: boolean;
  login: (input: LoginInput) => Promise<void>;
  register: (input: RegisterInput) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(() => tokenStorage.get() !== null);

  const logout = useCallback(() => {
    tokenStorage.clear();
    setUser(null);
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(logout);
    if (!tokenStorage.get()) return;
    api("/auth/me", MeResponseSchema)
      .then((r) => setUser(r.user))
      .catch(logout)
      .finally(() => setLoading(false));
  }, [logout]);

  const value = useMemo<AuthState>(() => {
    const handle = (r: { token: string; user: User }) => {
      tokenStorage.set(r.token);
      setUser(r.user);
    };
    return {
      user,
      loading,
      logout,
      login: async (input) => handle(await api("/auth/login", AuthResponseSchema, { method: "POST", json: input })),
      register: async (input) =>
        handle(await api("/auth/register", AuthResponseSchema, { method: "POST", json: input })),
    };
  }, [user, loading, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
