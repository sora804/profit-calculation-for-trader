import { HTTP_STATUS, fetchJson } from "./apiClient";
import { MIN_PASSWORD_LENGTH } from "./authRules";
import type { AuthCredentials, AuthMode, AuthUser } from "./types";

const AUTH_PATH_PREFIX = "/auth";
const AUTH_ERROR_MESSAGES: Record<number, string> = {
  [HTTP_STATUS.unauthorized]: "メールアドレスまたはパスワードが違います",
  [HTTP_STATUS.conflict]: "登録できませんでした。すでに登録済みの可能性があります",
  [HTTP_STATUS.unprocessableContent]: `入力内容を確認してください(Gmailのみ、パスワードは${MIN_PASSWORD_LENGTH}文字以上)`,
  [HTTP_STATUS.tooManyRequests]: "失敗が続いたため、しばらくしてから試してください",
};
const DEFAULT_AUTH_ERROR_MESSAGE = "通信に失敗しました。しばらくしてから試してください";

/**
 * HTTPステータスから、画面に出すエラー文を決める。サーバーの詳細文は出さない(内部情報を見せないため)。
 * @param status HTTPステータス
 * @returns 画面に出す文
 */
export function describeAuthError(status: number): string {
  return AUTH_ERROR_MESSAGES[status] ?? DEFAULT_AUTH_ERROR_MESSAGE;
}

/**
 * 登録またはログインを依頼する。成功するとサーバーがセッションCookieを付ける。
 * @param mode login か register
 * @param credentials メールとパスワード
 * @returns ログインしたユーザー。失敗時は画面に出せる文のErrorを投げる
 */
export async function requestAuthentication(mode: AuthMode, credentials: AuthCredentials): Promise<AuthUser> {
  const response = await fetchJson(`${AUTH_PATH_PREFIX}/${mode}`, "POST", {
    email: credentials.email.trim(),
    password: credentials.password,
  });
  if (!response.ok) throw new Error(describeAuthError(response.status));
  return (await response.json()) as AuthUser;
}

/**
 * 今ログインしているユーザーを問い合わせる。
 * @returns ユーザー。未ログイン(401)なら null。それ以外の失敗はErrorを投げる
 */
export async function requestCurrentUser(): Promise<AuthUser | null> {
  const response = await fetchJson(`${AUTH_PATH_PREFIX}/me`, "GET");
  if (response.status === HTTP_STATUS.unauthorized) return null;
  if (!response.ok) throw new Error(describeAuthError(response.status));
  return (await response.json()) as AuthUser;
}

/**
 * ログアウトを依頼する(サーバー側のセッション削除とCookie削除)。失敗時はErrorを投げる
 */
export async function requestLogout(): Promise<void> {
  const response = await fetchJson(`${AUTH_PATH_PREFIX}/logout`, "POST");
  if (!response.ok) throw new Error(describeAuthError(response.status));
}
