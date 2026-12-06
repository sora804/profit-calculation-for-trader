import { describe, expect, it } from "vitest";
import { decideAccess } from "@/lib/decideAccess";
import { describeProfitError } from "@/lib/requestProfitCalculation";

const LOGGED_IN_USER = { id: 1, email: "taro@gmail.com" };

describe("decideAccess", () => {
  it("確認中は待つ(ログイン済みでも一瞬ログイン画面へ飛ばさないため)", () => {
    expect(decideAccess(true, null)).toBe("wait");
    expect(decideAccess(true, LOGGED_IN_USER)).toBe("wait");
  });
  it("確認後、未ログインならログイン画面へ送る", () => expect(decideAccess(false, null)).toBe("redirect"));
  it("確認後、ログイン中なら表示する", () => expect(decideAccess(false, LOGGED_IN_USER)).toBe("allow"));
});

describe("利益計算の401", () => {
  it("期限切れとして再ログインを促す", () => expect(describeProfitError(401)).toContain("ログイン"));
});
