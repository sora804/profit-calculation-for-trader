// 仕入れ・販売で共通の入力項目(数値は入力欄の文字列のまま保持する。理由: 入力途中の空文字や小数点を壊さないため)
export type TradeBlockInput = {
  country: string;
  currency: string;
  platform: string;
  paymentMethod: string;
  unitPrice: string;
  quantity: string;
  shippingFee: string;
};

// 仕入れ入力。商品名が加わる
export type PurchaseInput = TradeBlockInput & { productName: string };

// 販売入力
export type SaleInput = TradeBlockInput;

// バックエンドへ送る形(snake_case。理由: FastAPI側のPython命名に合わせる)
export type ProfitRequest = {
  product_name: string;
  purchase: TradeBlockPayload;
  sale: TradeBlockPayload;
};

export type TradeBlockPayload = {
  country: string;
  currency: string;
  platform: string;
  payment_method: string;
  unit_price: string;
  quantity: string;
  shipping_fee: string;
};

// バックエンドの計算結果。金額は円。Decimalは文字列で届く(JSONでの誤差を避けるため)
export type ProfitResult = {
  profit_yen: string;
  sales_yen: string;
  purchase_yen: string;
  expense_yen: string;
  sale_country: string;
};

// ログイン中のユーザー(バックエンドの /auth/me の返り値。パスワードは含まれない)
export type AuthUser = {
  id: number;
  email: string;
};

// 認証画面の種類。API のパス(/auth/login, /auth/register)にもそのまま使う
export type AuthMode = "login" | "register";

// 認証画面の入力
export type AuthCredentials = {
  email: string;
  password: string;
};

// 利益計算の登録画面の入力全体(仕入れと販売を1つにまとめ、画面部品へ渡す引数を減らす)
export type ProfitFormValues = {
  purchase: PurchaseInput;
  sale: SaleInput;
};
