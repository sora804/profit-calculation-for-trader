"use client";

import { useState } from "react";
import { buildProfitRequest, requestProfitCalculation } from "@/lib/requestProfitCalculation";
import type { ProfitFormValues, ProfitResult, TradeBlockInput } from "@/lib/types";
import { validateProfitForm } from "@/lib/validateProfitForm";
import { ProfitInputScreen } from "./ProfitInputScreen";
import { ProfitResultScreen } from "./ProfitResultScreen";
import { useFormSubmission } from "./useFormSubmission";

const EMPTY_TRADE_BLOCK: TradeBlockInput = {
  country: "",
  currency: "",
  platform: "",
  paymentMethod: "",
  unitPrice: "",
  quantity: "",
  shippingFee: "0",
};
const INITIAL_FORM_VALUES: ProfitFormValues = {
  purchase: { ...EMPTY_TRADE_BLOCK, productName: "" },
  sale: EMPTY_TRADE_BLOCK,
};

/**
 * 登録画面と結果画面の切り替えと、入力値の保持を担う。
 * 戻るで入力が消えないよう、入力値は結果画面の間も保持する。
 * @returns 現在の画面のJSX
 */
export function ProfitCalculator() {
  const [formValues, setFormValues] = useState<ProfitFormValues>(INITIAL_FORM_VALUES);
  const [result, setResult] = useState<ProfitResult | null>(null);
  const { state, submit } = useFormSubmission({ fallbackMessage: "利益計算に失敗しました" });

  /** 検証→API呼び出し→結果画面へ。失敗時はエラー文を表示する */
  async function submitProfitCalculation() {
    const { purchase, sale } = formValues;
    await submit(validateProfitForm(purchase, sale), async () => {
      setResult(await requestProfitCalculation(buildProfitRequest(purchase, sale)));
    });
  }

  if (result !== null) {
    return <ProfitResultScreen result={result} onBack={() => setResult(null)} />;
  }
  return (
    <ProfitInputScreen
      form={{ values: formValues, onChange: setFormValues }}
      submission={state}
      onSubmit={submitProfitCalculation}
    />
  );
}
