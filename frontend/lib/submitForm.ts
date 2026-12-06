export type SubmissionOutcome = {
  errorMessages: string[];
  hasSucceeded: boolean;
};

/**
 * 送信処理を実行し、成否を画面表示用にまとめる。
 * 理由: ログイン画面と利益計算画面で同じ try/catch を複製しないため。
 * @param action 送信処理(失敗はErrorを投げる)
 * @param fallbackMessage Error以外が投げられたときに出す文
 * @returns 成功なら errorMessages は空。失敗なら例外の文を1件持つ
 */
export async function runSubmission(
  action: () => Promise<void>,
  fallbackMessage: string,
): Promise<SubmissionOutcome> {
  try {
    await action();
    return { errorMessages: [], hasSucceeded: true };
  } catch (error) {
    const message = error instanceof Error ? error.message : fallbackMessage;
    return { errorMessages: [message], hasSucceeded: false };
  }
}
