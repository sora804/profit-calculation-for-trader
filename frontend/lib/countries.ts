export type SupportedCountry = { name: string; currency: string };

// 対応国と通貨(出典: docs-JA/definingRequirements.md の「対応する国」)
export const SUPPORTED_COUNTRIES: readonly SupportedCountry[] = [
  { name: "アメリカ", currency: "USD" },
  { name: "日本", currency: "JPY" },
  { name: "イギリス", currency: "GBP" },
  { name: "オーストラリア", currency: "AUD" },
  { name: "中国", currency: "CNY" },
  { name: "台湾", currency: "TWD" },
  { name: "タイ", currency: "THB" },
  { name: "ベトナム", currency: "VND" },
  { name: "インドネシア", currency: "IDR" },
  { name: "マレーシア", currency: "MYR" },
  { name: "シンガポール", currency: "SGD" },
  { name: "フィリピン", currency: "PHP" },
  { name: "ドイツ", currency: "EUR" },
  { name: "フランス", currency: "EUR" },
  { name: "イタリア", currency: "EUR" },
  { name: "スペイン", currency: "EUR" },
];

/**
 * 国名から通貨コードを引く。
 * @param countryName 国名(例: "アメリカ")
 * @returns 通貨コード。未対応の国は空文字
 */
export function findCurrencyByCountry(countryName: string): string {
  const matchedCountry = SUPPORTED_COUNTRIES.find(
    (country) => country.name === countryName,
  );
  return matchedCountry?.currency ?? "";
}
