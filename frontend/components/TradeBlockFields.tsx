"use client";

import { SUPPORTED_COUNTRIES, findCurrencyByCountry } from "@/lib/countries";
import type { TradeBlockInput } from "@/lib/types";
import styles from "./forms.module.css";
import { TextField } from "./TextField";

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
      <TextField label="通貨" value={value.currency} onChange={(text) => updateField("currency", text)} />
      <TextField label={priceLabel} value={value.unitPrice} onChange={(text) => updateField("unitPrice", text)} inputMode="decimal" />
      <TextField label="数量" value={value.quantity} onChange={(text) => updateField("quantity", text)} inputMode="decimal" />
      <TextField label="プラットフォーム" value={value.platform} onChange={(text) => updateField("platform", text)} />
      <TextField label={paymentLabel} value={value.paymentMethod} onChange={(text) => updateField("paymentMethod", text)} />
      <TextField label="送料" value={value.shippingFee} onChange={(text) => updateField("shippingFee", text)} inputMode="decimal" />
    </>
  );
}
