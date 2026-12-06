"use client";

import type { PurchaseInput, SaleInput } from "@/lib/types";
import { TradeBlockFields } from "./TradeBlockFields";
import styles from "./forms.module.css";

type ProfitInputScreenProps = {
  purchase: PurchaseInput;
  sale: SaleInput;
  errorMessages: string[];
  isSubmitting: boolean;
  onChangePurchase: (nextPurchase: PurchaseInput) => void;
  onChangeSale: (nextSale: SaleInput) => void;
  onSubmit: () => void;
};

/**
 * 登録画面。仕入れブロックと販売ブロックを縦に並べ、最下部に計算ボタンを置く。
 * @param props 入力値・エラー・送信中フラグと各更新関数
 * @returns 登録画面のJSX
 */
export function ProfitInputScreen(props: ProfitInputScreenProps) {
  const { purchase, sale, errorMessages, isSubmitting } = props;

  return (
    <form
      className={styles.screen}
      onSubmit={(event) => {
        event.preventDefault();
        props.onSubmit();
      }}
    >
      <section className={styles.block}>
        <h2>仕入れ</h2>
        <label className={styles.field}>
          商品名
          <input
            value={purchase.productName}
            onChange={(event) => props.onChangePurchase({ ...purchase, productName: event.target.value })}
          />
        </label>
        <TradeBlockFields value={purchase} onChange={props.onChangePurchase} priceLabel="購入単価" paymentLabel="購入時の決済方法" />
      </section>

      <section className={styles.block}>
        <h2>販売</h2>
        <TradeBlockFields value={sale} onChange={props.onChangeSale} priceLabel="売却単価" paymentLabel="顧客の決済方法" />
      </section>

      {errorMessages.length > 0 && (
        <ul className={styles.errors} role="alert">
          {errorMessages.map((message) => <li key={message}>{message}</li>)}
        </ul>
      )}

      <button type="submit" className={styles.primaryButton} disabled={isSubmitting}>
        {isSubmitting ? "計算中..." : "利益計算する"}
      </button>
    </form>
  );
}
