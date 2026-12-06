import { readFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { GMAIL_PATTERN, MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH } from "@/lib/authRules";
import { validateAuthForm } from "@/lib/validateAuthForm";

// バックエンド(backend/tests/test_auth_rules_contract.py)も同じファイルを読み、両側の規則がずれたらどちらかのテストが落ちる
const SHARED_RULES_PATH = path.resolve(import.meta.dirname, "../../shared/auth_rules.json");
const sharedRules = JSON.parse(readFileSync(SHARED_RULES_PATH, "utf-8")) as {
  minPasswordLength: number;
  maxPasswordLength: number;
  gmailPatternCore: string;
  acceptedEmails: string[];
  rejectedEmails: string[];
};

const VALID_PASSWORD = "a".repeat(sharedRules.minPasswordLength);

function hasEmailError(email: string): boolean {
  return validateAuthForm({ email, password: VALID_PASSWORD }, "login").length > 0;
}

describe("共有の認証規則との一致", () => {
  it("パスワードの長さの定数が一致する", () => {
    expect(MIN_PASSWORD_LENGTH).toBe(sharedRules.minPasswordLength);
    expect(MAX_PASSWORD_LENGTH).toBe(sharedRules.maxPasswordLength);
  });
  it("Gmailの正規表現が一致する", () => {
    expect(GMAIL_PATTERN.source).toBe(`^${sharedRules.gmailPatternCore}$`);
  });
  it("受け入れるメールを通す", () => {
    for (const email of sharedRules.acceptedEmails) expect(hasEmailError(email), email).toBe(false);
  });
  it("拒否するメールを弾く", () => {
    for (const email of sharedRules.rejectedEmails) expect(hasEmailError(email), email).toBe(true);
  });
  it("登録のパスワードは最小長ちょうどで通り、1文字短いと弾く", () => {
    const email = sharedRules.acceptedEmails[0];
    const okErrors = validateAuthForm({ email, password: "a".repeat(sharedRules.minPasswordLength) }, "register");
    const shortErrors = validateAuthForm({ email, password: "a".repeat(sharedRules.minPasswordLength - 1) }, "register");
    expect(okErrors).toEqual([]);
    expect(shortErrors).toHaveLength(1);
  });
  it("最大長ちょうどで通り、1文字長いと弾く", () => {
    const email = sharedRules.acceptedEmails[0];
    expect(validateAuthForm({ email, password: "a".repeat(sharedRules.maxPasswordLength) }, "register")).toEqual([]);
    expect(validateAuthForm({ email, password: "a".repeat(sharedRules.maxPasswordLength + 1) }, "register")).toHaveLength(1);
  });
});
