"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { requestCurrentUser } from "@/lib/authApi";
import type { AuthUser } from "@/lib/types";

type AuthContextValue = {
  user: AuthUser | null;
  isLoading: boolean;
  setUser: (nextUser: AuthUser | null) => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

/**
 * ログイン状態を保持し、配下の画面で共有する。
 * 起動時に /auth/me で確認する。通信失敗は「未ログイン」として扱う(画面を止めないため)。
 * @param props children 配下の画面
 * @returns Provider
 */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // 起動時のログイン確認(画面が消えた後の応答は捨てる)
  useEffect(() => {
    let isCancelled = false;
    requestCurrentUser()
      .catch(() => null)
      .then((currentUser) => {
        if (isCancelled) return;
        setUser(currentUser);
        setIsLoading(false);
      });
    return () => {
      isCancelled = true;
    };
  }, []);

  return <AuthContext.Provider value={{ user, isLoading, setUser }}>{children}</AuthContext.Provider>;
}

/**
 * ログイン状態を読む。
 * @returns user(未ログインは null)、isLoading、setUser。AuthProviderの外で呼ぶとErrorを投げる
 */
export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (context === null) throw new Error("useAuth は AuthProvider の中で使ってください");
  return context;
}
