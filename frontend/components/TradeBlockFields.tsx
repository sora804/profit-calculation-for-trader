"use client";

import { SUPPORTED_COUNTRIES, findCurrencyByCountry } from "@/lib/countries";
import type { TradeBlockInput } from "@/lib/types";
import styles from "./forms.module.css";

type TradeBlockFieldsProps<T extends TradeBlockInput> = {
  value: T;
  onChange: (nextValue: T) => void;
  priceLabel: string;
  paymentLabel: string;
};

/**
 * 仕入れ・販売で共通の入力欄を表示する。国を変えると通貨が自動入力される(通貨は手で変更可)。
 * @param props value:現在の入力 / onChange:更新通知 / priceLabel:単価欄の名前 / paymentLabel:決済方法欄の名前
 * @returns 入力欄のJSX
 */
export function TradeBlockFields<T extends TradeBlockInput>(props: TradeBlockFieldsProps<T>) {
  const { value, onChange, priceLabel, paymentLabel } = props;

  /** 1項目だけ更新して親へ通知する。引数: 項目名とその新しい値 */
  function updateField(fieldName: keyof TradeBlockInput, fieldValue: string) {
    onChange({ ...value, [fieldName]: fieldValue });
  }

  /** 国の選択で通貨も同時に更新する。引数: 選ばれた国名 */
  function selectCountry(countryName: string) {
    onChange({ ...value, country: countryName, currency: findCurrencyByCountry(countryName) });
  }

  return (
    <>
      <label className={styles.field}>
        国
        <select value={value.country} onChange={(event) => selectCountry(event.target.value)}>
          <option value="">選択してください</option>
          {SUPPORTED_COUNTRIES.map((country) => (
            <option key={country.name} value={country.name}>{country.name}</option>
          ))}
        </select>
      </label>
      <label className={styles.field}>
        通貨
        <input value={value.currency} onChange={(event) => updateField("currency", event.target.value)} />
      </label>
      <label className={styles.field}>
        {priceLabel}
        <input inputMode="decimal" value={value.unitPrice} onChange={(event) => updateField("unitPrice", event.target.value)} />
      </label>
      <label className={styles.field}>
        数量
        <input inputMode="decimal" value={value.quantity} onChange={(event) => updateField("quantity", event.target.value)} />
      </label>
      <label className={styles.field}>
        プラットフォーム
        <input value={value.platform} onChange={(event) => updateField("platform", event.target.value)} />
      </label>
      <label className={styles.field}>
        {paymentLabel}
        <input value={value.paymentMethod} onChange={(event) => updateField("paymentMethod", event.target.value)} />
      </label>
      <label className={styles.field}>
        送料
        <input inputMode="decimal" value={value.shippingFee} onChange={(event) => updateField("shippingFee", event.target.value)} />
      </label>
    </>
  );
}
