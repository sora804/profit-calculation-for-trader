import type { AuthUser } from "./types";

export type AccessDecision = "wait" | "allow" | "redirect";

/**
 * ログイン必須の画面を、今出してよいか決める。
 * 理由: 「確認中」に未ログイン扱いで飛ばすと、ログイン済みでも毎回ログイン画面が一瞬出てしまうため、確認が終わるまで待つ。
 * @param isLoading ログイン状態を確認中か
 * @param user ログイン中のユーザー。未ログインは null
 * @returns wait:確認中 / allow:表示してよい / redirect:ログイン画面へ送る
 */
export function decideAccess(isLoading: boolean, user: AuthUser | null): AccessDecision {
  if (isLoading) return "wait";
  if (user === null) return "redirect";
  return "allow";
}
