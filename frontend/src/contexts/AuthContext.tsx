import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, tokenStore } from "../services/api";
import type { User } from "../types";

interface AuthCtx {
  user: User | null; loading: boolean;
  login: (tenant_slug: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}
const Ctx = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!tokenStore.get()) { setLoading(false); return; }
    api<User>("/api/v1/auth/me").then(setUser).catch(() => tokenStore.clear()).finally(() => setLoading(false));
  }, []);

  const login: AuthCtx["login"] = async (tenant_slug, email, password) => {
    const { access_token } = await api<{ access_token: string }>("/api/v1/auth/login", {
      method: "POST", body: JSON.stringify({ tenant_slug, email, password }),
    });
    tokenStore.set(access_token);
    setUser(await api<User>("/api/v1/auth/me"));
  };
  const logout = () => { tokenStore.clear(); setUser(null); };

  return <Ctx.Provider value={{ user, loading, login, logout }}>{children}</Ctx.Provider>;
}
export const useAuth = () => { const c = useContext(Ctx); if (!c) throw new Error("useAuth fora do AuthProvider"); return c; };
