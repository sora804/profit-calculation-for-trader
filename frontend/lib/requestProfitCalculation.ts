import type {
  ProfitRequest,
  ProfitResult,
  PurchaseInput,
  SaleInput,
  TradeBlockInput,
  TradeBlockPayload,
} from "./types";

const DEFAULT_API_BASE_URL = "http://localhost:8000";
const PROFIT_CALCULATION_PATH = "/profit-calculations";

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
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;

  // 送信
  const response = await fetch(`${apiBaseUrl}${PROFIT_CALCULATION_PATH}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify(request),
  });

  // 失敗時は早期に例外
  if (!response.ok) {
    throw new Error(`利益計算に失敗しました(HTTP ${response.status})`);
  }
  return (await response.json()) as ProfitResult;
}
