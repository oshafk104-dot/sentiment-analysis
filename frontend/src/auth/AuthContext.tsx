import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { AUTH_EXPIRED_EVENT } from "../api/client";
import * as authService from "./service";
import { clearAccessToken, getUsableAccessToken } from "./tokenStorage";

export type AuthStatus = "checking" | "unauthenticated" | "authenticated";

type AuthContextValue = {
  status: AuthStatus;
  isAuthenticated: boolean;
  currentUser: unknown | null;
  login: (credentials: authService.LoginCredentials) => Promise<void>;
  register: (details: authService.RegistrationDetails) => Promise<void>;
  refreshUser: () => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthStatus>("checking");
  const [currentUser, setCurrentUser] = useState<unknown | null>(null);

  const refreshUser = useCallback(async () => {
    const token = getUsableAccessToken();
    if (!token) {
      clearAccessToken();
      setCurrentUser(null);
      setStatus("unauthenticated");
      return;
    }

    try {
      const user = await authService.getCurrentUser();
      setCurrentUser(user);
      setStatus("authenticated");
    } catch (error) {
      clearAccessToken();
      setCurrentUser(null);
      setStatus("unauthenticated");
      throw error;
    }
  }, []);

  const login = useCallback(async (credentials: authService.LoginCredentials) => {
    await authService.login(credentials);
    await refreshUser();
  }, [refreshUser]);

  const register = useCallback(async (details: authService.RegistrationDetails) => {
    await authService.register(details);
  }, []);

  const logout = useCallback(async () => {
    try {
      await authService.logout();
    } finally {
      clearAccessToken();
      setCurrentUser(null);
      setStatus("unauthenticated");
    }
  }, []);

  useEffect(() => {
    function expireSession() {
      clearAccessToken();
      setCurrentUser(null);
      setStatus("unauthenticated");
      if (window.location.hash !== "#/login") window.location.hash = "#/login";
    }
    window.addEventListener(AUTH_EXPIRED_EVENT, expireSession);
    void refreshUser().catch(() => undefined);
    return () => window.removeEventListener(AUTH_EXPIRED_EVENT, expireSession);
  }, [refreshUser]);

  const value = useMemo(() => ({
    status,
    isAuthenticated: status === "authenticated",
    currentUser,
    login,
    register,
    refreshUser,
    logout,
  }), [status, currentUser, login, register, refreshUser, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within an AuthProvider.");
  return context;
}
