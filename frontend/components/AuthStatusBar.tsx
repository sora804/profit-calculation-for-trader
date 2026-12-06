"use client";

import Link from "next/link";
import { useState } from "react";
import { performLogout } from "@/lib/performLogout";
import { LOGIN_PATH, REGISTER_PATH } from "@/lib/routes";
import { useAuth } from "./AuthProvider";
import { ErrorMessageList } from "./ErrorMessageList";
import styles from "./forms.module.css";

/**
 * 画面上部のログイン状態表示。ログイン中はメールとログアウト、未ログインならリンクを出す。
 * 利益計算はログイン必須。未ログインの人はトップから /login へ送られるため、ここはリンクの案内を出す。
 * @returns バーのJSX
 */
export function AuthStatusBar() {
  const { user, isLoading, setUser } = useAuth();
  const [logoutErrorMessages, setLogoutErrorMessages] = useState<string[]>([]);

  /** ログアウトを依頼し、成功したときだけ未ログイン表示にする。失敗時はログイン表示のままエラーを出す(サーバーにセッションが残っている可能性があるため) */
  async function logout() {
    const outcome = await performLogout();
    setLogoutErrorMessages(outcome.errorMessages);
    if (outcome.hasSucceeded) setUser(null);
  }

  if (isLoading) return <nav className={styles.statusBar} aria-busy="true" />;
  if (user === null) {
    return (
      <nav className={styles.statusBar}>
        <Link href={LOGIN_PATH}>ログイン</Link>
        <Link href={REGISTER_PATH}>新規登録</Link>
      </nav>
    );
  }
  return (
    <nav className={styles.statusBar}>
      <span>{user.email}</span>
      <button type="button" className={styles.linkButton} onClick={logout}>ログアウト</button>
      <ErrorMessageList errorMessages={logoutErrorMessages} />
    </nav>
  );
}
