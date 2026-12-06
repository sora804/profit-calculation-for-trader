"use client";

import styles from "./forms.module.css";

type TextFieldProps = {
  label: string;
  value: string;
  onChange: (nextValue: string) => void;
  inputMode?: "decimal";
};

/**
 * ラベル付きの1行入力欄。
 * @param props label:欄の名前 / value:現在の値 / onChange:入力された文字列の通知 / inputMode:数値入力用のキーボード指定
 * @returns 入力欄のJSX
 */
export function TextField({ label, value, onChange, inputMode }: TextFieldProps) {
  return (
    <label className={styles.field}>
      {label}
      <input inputMode={inputMode} value={value} onChange={(event) => onChange(event.target.value)} />
    </label>
  );
}
