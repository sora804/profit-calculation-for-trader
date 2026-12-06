"use client";

import styles from "./forms.module.css";

/**
 * エラー文の一覧を表示する。無ければ何も出さない。
 * @param props errorMessages 表示するエラー文
 * @returns 一覧のJSX(0件なら null)
 */
export function ErrorMessageList({ errorMessages }: { errorMessages: string[] }) {
  if (errorMessages.length === 0) return null;
  return (
    <ul className={styles.errors} role="alert">
      {errorMessages.map((message) => <li key={message}>{message}</li>)}
    </ul>
  );
}
