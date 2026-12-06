"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { requestAuthentication } from "@/lib/authApi";
import { MIN_PASSWORD_LENGTH } from "@/lib/authRules";
import { HOME_PATH, LOGIN_PATH, REGISTER_PATH } from "@/lib/routes";
import type { AuthMode } from "@/lib/types";
import { validateAuthForm } from "@/lib/validateAuthForm";
import { useAuth } from "./AuthProvider";
import { ErrorMessageList } from "./ErrorMessageList";
import styles from "./forms.module.css";
import { useFormSubmission } from "./useFormSubmission";

type AuthModeText = { title: string; submit: string; otherPrompt: string; otherLabel: string; otherPath: string };

const MODE_TEXT: Record<AuthMode, AuthModeText> = {
  login: { title: "ログイン", submit: "ログインする", otherPrompt: "はじめての方はこちら", otherLabel: "新規登録する", otherPath: REGISTER_PATH },
  register: { title: "新規登録", submit: "登録する", otherPrompt: "登録済みの方はこちら", otherLabel: "ログイン画面へ", otherPath: LOGIN_PATH },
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
  const { state, submit } = useFormSubmission({ fallbackMessage: "失敗しました", keepSubmittingOnSuccess: true });
  const text = MODE_TEXT[mode];

  /** 検証→API→状態更新→トップへ。失敗時はエラー文を表示する */
  async function submitAuthentication() {
    await submit(validateAuthForm({ email, password }, mode), async () => {
      setUser(await requestAuthentication(mode, { email, password }));
      router.push(HOME_PATH);
    });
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
        パスワード{mode === "register" && `(${MIN_PASSWORD_LENGTH}文字以上)`}
        <input
          type="password"
          autoComplete={mode === "login" ? "current-password" : "new-password"}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
      </label>

      <ErrorMessageList errorMessages={state.errorMessages} />

      <button type="submit" className={styles.primaryButton} disabled={state.isSubmitting}>
        {state.isSubmitting ? "送信中..." : text.submit}
      </button>

      {/* もう一方の画面への案内。小さなリンクだと見落とされるため、区切り線と枠付きの大きなボタンにする */}
      <div className={styles.switchSection}>
        <p>{text.otherPrompt}</p>
        <Link href={text.otherPath} className={styles.outlineLinkButton}>{text.otherLabel}</Link>
      </div>
    </form>
  );
}
