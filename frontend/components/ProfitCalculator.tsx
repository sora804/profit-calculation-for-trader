"use client";

import { useState } from "react";
import { buildProfitRequest, requestProfitCalculation } from "@/lib/requestProfitCalculation";
import type { ProfitResult, PurchaseInput, SaleInput, TradeBlockInput } from "@/lib/types";
import { validateProfitForm } from "@/lib/validateProfitForm";
import { ProfitInputScreen } from "./ProfitInputScreen";
import { ProfitResultScreen } from "./ProfitResultScreen";

const EMPTY_TRADE_BLOCK: TradeBlockInput = {
  country: "",
  currency: "",
  platform: "",
  paymentMethod: "",
  unitPrice: "",
  quantity: "",
  shippingFee: "0",
};

/**
 * 登録画面と結果画面の切り替えと、入力値の保持を担う。
 * 戻るで入力が消えないよう、入力値は結果画面の間も保持する。
 * @returns 現在の画面のJSX
 */
export function ProfitCalculator() {
  const [purchase, setPurchase] = useState<PurchaseInput>({ ...EMPTY_TRADE_BLOCK, productName: "" });
  const [sale, setSale] = useState<SaleInput>(EMPTY_TRADE_BLOCK);
  const [result, setResult] = useState<ProfitResult | null>(null);
  const [errorMessages, setErrorMessages] = useState<string[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);

  /** 検証→API呼び出し→結果画面へ。失敗時はエラー文を表示する */
  async function submitProfitCalculation() {
    // 入力検証
    const validationErrors = validateProfitForm(purchase, sale);
    setErrorMessages(validationErrors);
    if (validationErrors.length > 0) return;

    // 計算依頼
    setIsSubmitting(true);
    try {
      setResult(await requestProfitCalculation(buildProfitRequest(purchase, sale)));
    } catch (error) {
      setErrorMessages([error instanceof Error ? error.message : "利益計算に失敗しました"]);
    } finally {
      setIsSubmitting(false);
    }
  }

  if (result !== null) {
    return <ProfitResultScreen result={result} onBack={() => setResult(null)} />;
  }
  return (
    <ProfitInputScreen
      purchase={purchase}
      sale={sale}
      errorMessages={errorMessages}
      isSubmitting={isSubmitting}
      onChangePurchase={setPurchase}
      onChangeSale={setSale}
      onSubmit={submitProfitCalculation}
    />
  );
}
