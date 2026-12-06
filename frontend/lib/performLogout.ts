import { requestLogout } from "./authApi";
import { runSubmission, type SubmissionOutcome } from "./submitForm";

const LOGOUT_FAILURE_MESSAGE = "ログアウトに失敗しました。もう一度試してください";

/**
 * ログアウトを依頼し、成否を返す。
 * 理由: 失敗したのに「ログアウトした」と見せると、サーバーにセッションが残ったまま本人が気づかないため。呼び出し側は成功のときだけ未ログイン表示にする。
 * @returns 成功なら hasSucceeded が true。失敗なら画面に出す文を持つ
 */
export function performLogout(): Promise<SubmissionOutcome> {
  return runSubmission(requestLogout, LOGOUT_FAILURE_MESSAGE);
}
