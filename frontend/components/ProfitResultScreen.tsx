"use client";

import { formatYen } from "@/lib/formatYen";
import type { ProfitResult } from "@/lib/types";
import styles from "./forms.module.css";

type ProfitResultScreenProps = {
  result: ProfitResult;
  onBack: () => void;
};

/**
 * 計算結果画面。利益を最上部に大きく出し、その下に内訳(売り値・仕入れ値・経費)を出す。
 * @param props result:計算結果 / onBack:戻るボタンの動作
 * @returns 結果画面のJSX
 */
export function ProfitResultScreen({ result, onBack }: ProfitResultScreenProps) {
  return (
    <div className={styles.screen}>
      <section className={styles.profitBox}>
        <p>利益</p>
        <p className={styles.profitAmount}>{formatYen(result.profit_yen)}</p>
      </section>

      <dl className={styles.breakdown}>
        <dt>売り値({result.sale_country})</dt>
        <dd>{formatYen(result.sales_yen)}</dd>
        <dt>仕入れ値</dt>
        <dd>− {formatYen(result.purchase_yen)}</dd>
        <dt>経費</dt>
        <dd>− {formatYen(result.expense_yen)}</dd>
      </dl>

      <button type="button" className={styles.secondaryButton} onClick={onBack}>戻る</button>
    </div>
  );
}
