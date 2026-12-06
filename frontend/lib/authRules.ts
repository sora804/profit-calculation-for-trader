// 認証の入力規則。バックエンド(auth_schemas.py / gmail_address_validator.py)と同じ値。
// 画面の検証とエラー文の両方がこの値を使い、数字の二重管理を避ける
export const MIN_PASSWORD_LENGTH = 10;
export const MAX_PASSWORD_LENGTH = 128;
export const GMAIL_PATTERN = /^[a-z0-9._%+-]+@gmail\.com$/;
