/**
 * 円金額の文字列を表示用に整形する。
 * @param amountText 金額の文字列(例: "12345.6")
 * @returns "¥12,346" 形式。数値でなければ元の文字列に円記号を付けず返す
 */
export function formatYen(amountText: string): string {
  const amount = Number(amountText);
  if (!Number.isFinite(amount)) return amountText;
  return `¥${Math.round(amount).toLocaleString("ja-JP")}`;
}
