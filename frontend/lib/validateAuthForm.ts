import type { AuthCredentials, AuthMode } from "./types";

const MIN_PASSWORD_LENGTH = 10; // バックエンド(auth_schemas.py)と同じ値
const MAX_PASSWORD_LENGTH = 128;
const GMAIL_PATTERN = /^[a-z0-9._%+-]+@gmail\.com$/;

/**
 * 認証画面の入力を検証する。サーバー側でも検証するが、往復せずに早く知らせるため。
 * @param credentials メールとパスワード
 * @param mode login か register。パスワードの長さ規則は登録時だけ示す(ログイン時に規則を推測させないため)
 * @returns エラー文の配列。問題なければ空
 */
export function validateAuthForm(credentials: AuthCredentials, mode: AuthMode): string[] {
  const errorMessages: string[] = [];

  // メール(前後の空白と大文字小文字は無視。バックエンドと同じ正規化)
  if (!GMAIL_PATTERN.test(credentials.email.trim().toLowerCase())) {
    errorMessages.push("Gmailアドレスを入力してください");
  }

  // パスワード
  if (credentials.password === "") {
    errorMessages.push("パスワードを入力してください");
    return errorMessages;
  }
  if (credentials.password.length > MAX_PASSWORD_LENGTH) {
    errorMessages.push(`パスワードは${MAX_PASSWORD_LENGTH}文字以内にしてください`);
  }
  if (mode === "register" && credentials.password.length < MIN_PASSWORD_LENGTH) {
    errorMessages.push(`パスワードは${MIN_PASSWORD_LENGTH}文字以上にしてください`);
  }
  return errorMessages;
}
