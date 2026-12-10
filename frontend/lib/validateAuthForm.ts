import { GMAIL_PATTERN, MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH } from "./authRules";
import type { AuthCredentials, AuthMode } from "./types";

/**
 * メール欄を検証する。前後の空白と大文字小文字は無視する(バックエンドと同じ正規化)。
 * @param email 入力されたメール
 * @returns エラー文の配列。問題なければ空
 */
function validateEmail(email: string): string[] {
  const isGmailAddress = GMAIL_PATTERN.test(email.trim().toLowerCase());
  return isGmailAddress ? [] : ["Gmailアドレスを入力してください"];
}

/**
 * パスワード欄を検証する。長さの下限は登録時だけ示す(ログイン時に規則を推測させないため)。
 * @param password 入力されたパスワード
 * @param mode login か register
 * @returns エラー文の配列。問題なければ空
 */
function validatePassword(password: string, mode: AuthMode): string[] {
  // 未入力
  if (password === "") return ["パスワードを入力してください"];

  // 上限
  if (password.length > MAX_PASSWORD_LENGTH) return [`パスワードは${MAX_PASSWORD_LENGTH}文字以内にしてください`];

  // 下限(登録時のみ)
  const isTooShort = mode === "register" && password.length < MIN_PASSWORD_LENGTH;
  return isTooShort ? [`パスワードは${MIN_PASSWORD_LENGTH}文字以上にしてください`] : [];
}

/**
 * 認証画面の入力を検証する。サーバー側でも検証するが、往復せずに早く知らせるため。
 * @param credentials メールとパスワード
 * @param mode login か register
 * @returns エラー文の配列。問題なければ空
 */
export function validateAuthForm(credentials: AuthCredentials, mode: AuthMode): string[] {
  return [...validateEmail(credentials.email), ...validatePassword(credentials.password, mode)];
}
