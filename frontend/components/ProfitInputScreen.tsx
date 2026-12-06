"use client";

import type { ProfitFormValues } from "@/lib/types";
import { ErrorMessageList } from "./ErrorMessageList";
import { TextField } from "./TextField";
import { TradeBlockFields } from "./TradeBlockFields";
import styles from "./forms.module.css";
import type { SubmissionState } from "./useFormSubmission";

// 入力値と、その更新方法。1つにまとめて画面部品へ渡す引数を減らす
export type ProfitFormBinding = {
  values: ProfitFormValues;
  onChange: (nextValues: ProfitFormValues) => void;
};

type ProfitInputScreenProps = {
  form: ProfitFormBinding;
  submission: SubmissionState;
  onSubmit: () => void;
};

/**
 * 登録画面。仕入れブロックと販売ブロックを縦に並べ、最下部に計算ボタンを置く。
 * @param props form:入力値と更新関数 / submission:エラー文と送信中フラグ / onSubmit:計算ボタンの動作
 * @returns 登録画面のJSX
 */
export function ProfitInputScreen({ form, submission, onSubmit }: ProfitInputScreenProps) {
  const { purchase, sale } = form.values;

  return (
    <form
      className={styles.screen}
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
    >
      <section className={styles.block}>
        <h2>仕入れ</h2>
        <TextField
          label="商品名"
          value={purchase.productName}
          onChange={(productName) => form.onChange({ ...form.values, purchase: { ...purchase, productName } })}
        />
        <TradeBlockFields
          value={purchase}
          onChange={(nextPurchase) => form.onChange({ ...form.values, purchase: nextPurchase })}
          priceLabel="購入単価"
          paymentLabel="購入時の決済方法"
        />
      </section>

      <section className={styles.block}>
        <h2>販売</h2>
        <TradeBlockFields
          value={sale}
          onChange={(nextSale) => form.onChange({ ...form.values, sale: nextSale })}
          priceLabel="売却単価"
          paymentLabel="顧客の決済方法"
        />
      </section>

      <ErrorMessageList errorMessages={submission.errorMessages} />

      <button type="submit" className={styles.primaryButton} disabled={submission.isSubmitting}>
        {submission.isSubmitting ? "計算中..." : "利益計算する"}
      </button>
    </form>
  );
}
