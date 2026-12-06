import { afterEach, describe, expect, it, vi } from "vitest";
import { HTTP_STATUS, fetchJson } from "@/lib/apiClient";
import { describeAuthError } from "@/lib/authApi";
import { MIN_PASSWORD_LENGTH } from "@/lib/authRules";
import { describeProfitError, requestProfitCalculation } from "@/lib/requestProfitCalculation";
import { HOME_PATH, LOGIN_PATH, REGISTER_PATH } from "@/lib/routes";
import { runSubmission } from "@/lib/submitForm";
import type { ProfitRequest } from "@/lib/types";

const EMPTY_REQUEST: ProfitRequest = {
  product_name: "",
  purchase: { country: "", currency: "", platform: "", payment_method: "", unit_price: "", quantity: "", shipping_fee: "" },
  sale: { country: "", currency: "", platform: "", payment_method: "", unit_price: "", quantity: "", shipping_fee: "" },
};

function stubFetch(status: number, body: unknown = {}) {
  const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status }));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

afterEach(() => vi.unstubAllGlobals());

describe("runSubmission", () => {
  it("成功ならエラーなし", async () => {
    expect(await runSubmission(async () => {}, "既定")).toEqual({ errorMessages: [], hasSucceeded: true });
  });
  it("Errorの文をそのまま返す", async () => {
    const outcome = await runSubmission(async () => { throw new Error("通信失敗"); }, "既定");
    expect(outcome).toEqual({ errorMessages: ["通信失敗"], hasSucceeded: false });
  });
  it("Error以外が投げられたら既定の文を返す", async () => {
    const outcome = await runSubmission(async () => { throw "文字列"; }, "既定");
    expect(outcome.errorMessages).toEqual(["既定"]);
  });
});

describe("fetchJson", () => {
  it("本文があればJSONで送りCookieを含める", async () => {
    const fetchMock = stubFetch(200);
    await fetchJson("/x", "POST", { a: 1 });
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("http://localhost:8000/x");
    expect(options.credentials).toBe("include");
    expect(options.headers).toEqual({ "Content-Type": "application/json" });
    expect(options.body).toBe('{"a":1}');
  });
  it("本文が無ければヘッダーも本文も付けない", async () => {
    const fetchMock = stubFetch(200);
    await fetchJson("/x", "GET");
    const [, options] = fetchMock.mock.calls[0];
    expect(options.headers).toBeUndefined();
    expect(options.body).toBeUndefined();
  });
});

describe("describeProfitError", () => {
  it("422と503は専用の文", () => {
    expect(describeProfitError(HTTP_STATUS.unprocessableContent)).toContain("入力内容");
    expect(describeProfitError(HTTP_STATUS.serviceUnavailable)).toContain("為替レート");
  });
  it("その他はステータス番号を添える", () => expect(describeProfitError(500)).toContain("HTTP 500"));
});

describe("requestProfitCalculation", () => {
  it("成功すると結果を返す", async () => {
    stubFetch(200, { profit_yen: "100" });
    expect((await requestProfitCalculation(EMPTY_REQUEST)).profit_yen).toBe("100");
  });
  it("失敗時はステータスに応じた文のErrorを投げる", async () => {
    stubFetch(503);
    await expect(requestProfitCalculation(EMPTY_REQUEST)).rejects.toThrow("為替レート");
  });
});

describe("共通の定数", () => {
  it("422のエラー文はパスワードの最小文字数の定数を使う", () => {
    expect(describeAuthError(HTTP_STATUS.unprocessableContent)).toContain(`${MIN_PASSWORD_LENGTH}文字以上`);
  });
  it("画面のパスは重複しない", () => {
    expect(new Set([HOME_PATH, LOGIN_PATH, REGISTER_PATH]).size).toBe(3);
  });
});
