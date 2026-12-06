"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { requestAuthentication } from "@/lib/authApi";
import type { AuthMode } from "@/lib/types";
import { validateAuthForm } from "@/lib/validateAuthForm";
import { useAuth } from "./AuthProvider";
import styles from "./forms.module.css";

const HOME_PATH = "/";
const MODE_TEXT: Record<AuthMode, { title: string; submit: string; otherLabel: string; otherPath: string }> = {
  login: { title: "ログイン", submit: "ログインする", otherLabel: "新規登録はこちら", otherPath: "/register" },
  register: { title: "新規登録", submit: "登録する", otherLabel: "ログインはこちら", otherPath: "/login" },
};

/**
 * ログイン・新規登録の共通フォーム。成功すると状態を更新してトップへ移動する。
 * @param props mode login か register
 * @returns フォームのJSX
 */
export function AuthForm({ mode }: { mode: AuthMode }) {
  const router = useRouter();
  const { setUser } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errorMessages, setErrorMessages] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const text = MODE_TEXT[mode];

  /** 検証→API→状態更新→トップへ。失敗時はエラー文を表示する */
  async function submitAuthentication() {
    // 入力検証
    const validationErrors = validateAuthForm({ email, password }, mode);
    setErrorMessages(validationErrors);
    if (validationErrors.length > 0) return;

    // 認証依頼
    setIsSubmitting(true);
    try {
      setUser(await requestAuthentication(mode, { email, password }));
      router.push(HOME_PATH);
    } catch (error) {
      setErrorMessages([error instanceof Error ? error.message : "失敗しました"]);
      setIsSubmitting(false);
    }
  }

  return (
    <form
      className={styles.screen}
      onSubmit={(event) => {
        event.preventDefault();
        void submitAuthentication();
      }}
    >
      <h1>{text.title}</h1>
      <label className={styles.field}>
        Gmailアドレス
        <input type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} />
      </label>
      <label className={styles.field}>
        パスワード{mode === "register" && "(10文字以上)"}
        <input
          type="password"
          autoComplete={mode === "login" ? "current-password" : "new-password"}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
      </label>

      {errorMessages.length > 0 && (
        <ul className={styles.errors} role="alert">
          {errorMessages.map((message) => <li key={message}>{message}</li>)}
        </ul>
      )}

      <button type="submit" className={styles.primaryButton} disabled={isSubmitting}>
        {isSubmitting ? "送信中..." : text.submit}
      </button>
      <Link href={text.otherPath}>{text.otherLabel}</Link>
    </form>
  );
}
