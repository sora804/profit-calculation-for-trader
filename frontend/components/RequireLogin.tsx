"use client";

import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";
import { decideAccess } from "@/lib/decideAccess";
import { LOGIN_PATH } from "@/lib/routes";
import { useAuth } from "./AuthProvider";

/**
 * ログインしている人にだけ中身を見せる。未ログインならログイン画面へ移動する。
 * 理由: サーバー側(API)でも401で止めているが、画面でも入力させる前に案内するため。
 * @param props children ログイン必須の画面
 * @returns 中身のJSX。確認中・移動中は何も出さない
 */
export function RequireLogin({ children }: { children: ReactNode }) {
  const router = useRouter();
  const { user, isLoading } = useAuth();
  const accessDecision = decideAccess(isLoading, user);

  // 未ログインならログイン画面へ移動
  useEffect(() => {
    if (accessDecision === "redirect") router.replace(LOGIN_PATH);
  }, [accessDecision, router]);

  if (accessDecision !== "allow") return null;
  return <>{children}</>;
}
