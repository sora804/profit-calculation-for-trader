import type {
  ProfitRequest,
  ProfitResult,
  PurchaseInput,
  SaleInput,
  TradeBlockInput,
  TradeBlockPayload,
} from "./types";
import { HTTP_STATUS, fetchJson } from "./apiClient";

const PROFIT_CALCULATION_PATH = "/profit-calculations";
const PROFIT_ERROR_MESSAGES: Record<number, string> = {
  [HTTP_STATUS.unauthorized]: "ログインの有効期限が切れました。もう一度ログインしてください",
  [HTTP_STATUS.unprocessableContent]: "入力内容を確認してください(対応していない通貨の可能性があります)",
  [HTTP_STATUS.serviceUnavailable]: "為替レートを取得できませんでした。しばらくしてから試してください",
};

/**
 * HTTPステータスから、画面に出す利益計算のエラー文を決める。
 * @param status HTTPステータス
 * @returns 画面に出す文。専用の文が無いステータスはステータス番号を添える
 */
export function describeProfitError(status: number): string {
  return PROFIT_ERROR_MESSAGES[status] ?? `利益計算に失敗しました(HTTP ${status})`;
}

/**
 * 画面の共通項目をAPI送信用の形に変える。
 * @param block 画面の入力
 * @returns snake_caseの送信用データ
 */
function buildTradeBlockPayload(block: TradeBlockInput): TradeBlockPayload {
  return {
    country: block.country,
    currency: block.currency.trim().toUpperCase(),
    platform: block.platform.trim(),
    payment_method: block.paymentMethod.trim(),
    unit_price: block.unitPrice.trim(),
    quantity: block.quantity.trim(),
    shipping_fee: block.shippingFee.trim(),
  };
}

/**
 * 画面の入力からAPIリクエストを組み立てる。
 * @param purchase 仕入れ入力
 * @param sale 販売入力
 * @returns 送信用リクエスト
 */
export function buildProfitRequest(purchase: PurchaseInput, sale: SaleInput): ProfitRequest {
  return {
    product_name: purchase.productName.trim(),
    purchase: buildTradeBlockPayload(purchase),
    sale: buildTradeBlockPayload(sale),
  };
}

/**
 * バックエンドへ利益計算を依頼する。
 * @param request 送信用リクエスト
 * @returns 計算結果。HTTPエラー時はErrorを投げる
 */
export async function requestProfitCalculation(request: ProfitRequest): Promise<ProfitResult> {
  // 送信
  const response = await fetchJson(PROFIT_CALCULATION_PATH, "POST", request);

  // 失敗時は早期に例外
  if (!response.ok) throw new Error(describeProfitError(response.status));
  return (await response.json()) as ProfitResult;
}
