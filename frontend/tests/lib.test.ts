import { describe, expect, it } from "vitest";
import { findCurrencyByCountry } from "@/lib/countries";
import { formatYen } from "@/lib/formatYen";
import { buildProfitRequest } from "@/lib/requestProfitCalculation";
import type { PurchaseInput, SaleInput } from "@/lib/types";
import { validateProfitForm } from "@/lib/validateProfitForm";

const VALID_PURCHASE: PurchaseInput = {
  productName: "カメラ", country: "アメリカ", currency: "USD", platform: "eBay",
  paymentMethod: "カード", unitPrice: "100", quantity: "2", shippingFee: "10",
};
const VALID_SALE: SaleInput = {
  country: "日本", currency: "JPY", platform: "メルカリ",
  paymentMethod: "カード", unitPrice: "30000", quantity: "2", shippingFee: "0",
};

describe("findCurrencyByCountry", () => {
  it("対応国の通貨を返す", () => expect(findCurrencyByCountry("ドイツ")).toBe("EUR"));
  it("未対応国は空文字", () => expect(findCurrencyByCountry("ブラジル")).toBe(""));
});

describe("validateProfitForm", () => {
  it("正常な入力はエラーなし", () => expect(validateProfitForm(VALID_PURCHASE, VALID_SALE)).toEqual([]));
  it("送料0は許可", () => expect(validateProfitForm(VALID_PURCHASE, { ...VALID_SALE, shippingFee: "0" })).toEqual([]));
  it("商品名が空ならエラー", () => {
    expect(validateProfitForm({ ...VALID_PURCHASE, productName: " " }, VALID_SALE)).toContain("商品名を入力してください");
  });
  it("単価が0以下・非数値ならエラー", () => {
    expect(validateProfitForm({ ...VALID_PURCHASE, unitPrice: "0" }, VALID_SALE)).toHaveLength(1);
    expect(validateProfitForm(VALID_PURCHASE, { ...VALID_SALE, unitPrice: "abc" })).toHaveLength(1);
  });
  it("送料が負ならエラー", () => {
    expect(validateProfitForm(VALID_PURCHASE, { ...VALID_SALE, shippingFee: "-1" })).toHaveLength(1);
  });
  it("国未選択ならエラー", () => {
    expect(validateProfitForm({ ...VALID_PURCHASE, country: "" }, VALID_SALE)).toHaveLength(1);
  });
});

describe("buildProfitRequest", () => {
  it("snake_caseに変換し通貨を大文字にする", () => {
    const request = buildProfitRequest({ ...VALID_PURCHASE, currency: "usd" }, VALID_SALE);
    expect(request.purchase.currency).toBe("USD");
    expect(request.purchase.payment_method).toBe("カード");
    expect(request.product_name).toBe("カメラ");
  });
});

describe("formatYen", () => {
  it("3桁区切りにする", () => expect(formatYen("12345.6")).toBe("¥12,346"));
  it("数値でなければそのまま返す", () => expect(formatYen("abc")).toBe("abc"));
});
