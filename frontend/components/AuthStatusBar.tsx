"use client";

import Link from "next/link";
import { requestLogout } from "@/lib/authApi";
import { useAuth } from "./AuthProvider";
import styles from "./forms.module.css";

/**
 * 画面上部のログイン状態表示。ログイン中はメールとログアウト、未ログインならリンクを出す。
 * 利益計算はログイン不要のため、ここは案内だけで画面を遮らない。
 * @returns バーのJSX
 */
export function AuthStatusBar() {
  const { user, isLoading, setUser } = useAuth();

  /** ログアウトを依頼し、成否にかかわらず画面は未ログイン表示にする(Cookieはサーバーが期限で無効にするため) */
  async function logout() {
    try {
      await requestLogout();
    } finally {
      setUser(null);
    }
  }

  if (isLoading) return <nav className={styles.statusBar} aria-busy="true" />;
  if (user === null) {
    return (
      <nav className={styles.statusBar}>
        <Link href="/login">ログイン</Link>
        <Link href="/register">新規登録</Link>
      </nav>
    );
  }
  return (
    <nav className={styles.statusBar}>
      <span>{user.email}</span>
      <button type="button" className={styles.linkButton} onClick={logout}>ログアウト</button>
    </nav>
  );
}
