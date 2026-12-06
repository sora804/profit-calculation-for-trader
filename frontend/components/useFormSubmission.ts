"use client";

import { useState } from "react";
import { runSubmission } from "@/lib/submitForm";

export type SubmissionState = {
  errorMessages: string[];
  isSubmitting: boolean;
};

type FormSubmissionOptions = {
  fallbackMessage: string;
  // true なら成功後も送信中のままにする(画面遷移までの二重送信を防ぐため)
  keepSubmittingOnSuccess?: boolean;
};

const INITIAL_STATE: SubmissionState = { errorMessages: [], isSubmitting: false };

/**
 * 「検証 → エラー表示 → 送信中フラグ → 送信 → 失敗時のエラー表示」を共通化するフック。
 * @param options fallbackMessage:想定外の失敗の文 / keepSubmittingOnSuccess:成功後も送信中のままにするか
 * @returns state:表示用の状態 / submit:検証結果と送信処理を渡して実行する関数
 */
export function useFormSubmission(options: FormSubmissionOptions) {
  const [state, setState] = useState<SubmissionState>(INITIAL_STATE);

  /** 検証エラーがあれば表示して止まる。無ければ送信し、失敗時にエラーを表示する */
  async function submit(validationErrors: string[], action: () => Promise<void>): Promise<void> {
    // 入力検証
    if (validationErrors.length > 0) {
      setState({ errorMessages: validationErrors, isSubmitting: false });
      return;
    }

    // 送信
    setState({ errorMessages: [], isSubmitting: true });
    const outcome = await runSubmission(action, options.fallbackMessage);
    const isStillSubmitting = outcome.hasSucceeded && options.keepSubmittingOnSuccess === true;
    setState({ errorMessages: outcome.errorMessages, isSubmitting: isStillSubmitting });
  }

  return { state, submit };
}
