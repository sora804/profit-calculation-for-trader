import type { PurchaseInput, SaleInput, TradeBlockInput } from "./types";

/**
 * 文字列が0以上の数値か判定する。
 * @param text 入力欄の文字列
 * @returns 0以上の有限数ならtrue(空文字はfalse)
 */
function isNonNegativeNumber(text: string): boolean {
  if (text.trim() === "") return false;
  const parsedNumber = Number(text);
  return Number.isFinite(parsedNumber) && parsedNumber >= 0;
}

/**
 * 文字列が0より大きい数値か判定する。
 * @param text 入力欄の文字列
 * @returns 0より大きい有限数ならtrue
 */
function isPositiveNumber(text: string): boolean {
  return isNonNegativeNumber(text) && Number(text) > 0;
}

/**
 * 仕入れ・販売の共通項目を検証する。
 * @param block 検証する入力
 * @param blockLabel エラー文に付ける見出し(例: "仕入れ")
 * @returns エラー文の配列。問題なければ空
 */
function validateTradeBlock(block: TradeBlockInput, blockLabel: string): string[] {
  const errorMessages: string[] = [];

  // 必須の文字項目
  if (block.country === "") errorMessages.push(`${blockLabel}の国を選んでください`);
  if (block.currency.trim() === "") errorMessages.push(`${blockLabel}の通貨を入力してください`);
  if (block.platform.trim() === "") errorMessages.push(`${blockLabel}のプラットフォームを入力してください`);
  if (block.paymentMethod.trim() === "") errorMessages.push(`${blockLabel}の決済方法を入力してください`);

  // 数値項目(単価と数量は正、送料は0以上)
  if (!isPositiveNumber(block.unitPrice)) errorMessages.push(`${blockLabel}の単価は0より大きい数値にしてください`);
  if (!isPositiveNumber(block.quantity)) errorMessages.push(`${blockLabel}の数量は0より大きい数値にしてください`);
  if (!isNonNegativeNumber(block.shippingFee)) errorMessages.push(`${blockLabel}の送料は0以上の数値にしてください`);

  return errorMessages;
}

/**
 * 登録画面の入力全体を検証する。
 * @param purchase 仕入れ入力
 * @param sale 販売入力
 * @returns エラー文の配列。問題なければ空
 */
export function validateProfitForm(purchase: PurchaseInput, sale: SaleInput): string[] {
  const productNameErrors =
    purchase.productName.trim() === "" ? ["商品名を入力してください"] : [];
  return [
    ...productNameErrors,
    ...validateTradeBlock(purchase, "仕入れ"),
    ...validateTradeBlock(sale, "販売"),
  ];
}
