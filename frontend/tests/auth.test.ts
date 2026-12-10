import { afterEach, describe, expect, it, vi } from "vitest";
import { describeAuthError, requestAuthentication, requestCurrentUser, requestLogout } from "@/lib/authApi";
import { validateAuthForm } from "@/lib/validateAuthForm";

const VALID_CREDENTIALS = { email: "taro@gmail.com", password: "correct-password" };

/** fetch を、指定したステータスとJSONを返す偽物に差し替える */
function stubFetch(status: number, body: unknown = {}) {
  const NO_BODY_STATUS = 204; // 204のResponseは本文を持てない
  const responseBody = status === NO_BODY_STATUS ? null : JSON.stringify(body);
  const fetchMock = vi.fn().mockResolvedValue(new Response(responseBody, { status }));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

afterEach(() => vi.unstubAllGlobals());

describe("validateAuthForm", () => {
  it("正常な登録入力はエラーなし", () => expect(validateAuthForm(VALID_CREDENTIALS, "register")).toEqual([]));
  it("大文字・前後の空白のGmailは許可", () => {
    expect(validateAuthForm({ ...VALID_CREDENTIALS, email: " Taro@Gmail.com " }, "login")).toEqual([]);
  });
  it("Gmail以外はエラー", () => {
    expect(validateAuthForm({ ...VALID_CREDENTIALS, email: "a@example.com" }, "login")).toHaveLength(1);
    expect(validateAuthForm({ ...VALID_CREDENTIALS, email: "" }, "login")).toHaveLength(1);
  });
  it("登録では短いパスワードがエラー", () => {
    expect(validateAuthForm({ ...VALID_CREDENTIALS, password: "short" }, "register")).toHaveLength(1);
  });
  it("ログインでは短いパスワードでも長さの規則を示さない", () => {
    expect(validateAuthForm({ ...VALID_CREDENTIALS, password: "short" }, "login")).toEqual([]);
  });
  it("メールとパスワードの両方が不正なら、メール・パスワードの順に両方返す", () => {
    expect(validateAuthForm({ email: "", password: "" }, "login")).toEqual([
      "Gmailアドレスを入力してください",
      "パスワードを入力してください",
    ]);
  });
  it("パスワードが空・長すぎるとエラー", () => {
    expect(validateAuthForm({ ...VALID_CREDENTIALS, password: "" }, "login")).toHaveLength(1);
    expect(validateAuthForm({ ...VALID_CREDENTIALS, password: "a".repeat(129) }, "login")).toHaveLength(1);
  });
});

describe("describeAuthError", () => {
  it("既知のステータスは専用の文", () => expect(describeAuthError(401)).toContain("違います"));
  it("未知のステータスは汎用の文", () => expect(describeAuthError(500)).toContain("通信に失敗"));
});

describe("requestAuthentication", () => {
  it("成功するとユーザーを返し、Cookieを送受信する設定で送る", async () => {
    const fetchMock = stubFetch(200, { id: 1, email: "taro@gmail.com" });
    const user = await requestAuthentication("login", { email: " taro@gmail.com ", password: "pw" });
    expect(user.email).toBe("taro@gmail.com");
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("http://localhost:8000/auth/login");
    expect(options.credentials).toBe("include");
    expect(JSON.parse(options.body).email).toBe("taro@gmail.com");
  });
  it("登録は /auth/register に送る", async () => {
    const fetchMock = stubFetch(201, { id: 1, email: "taro@gmail.com" });
    await requestAuthentication("register", VALID_CREDENTIALS);
    expect(fetchMock.mock.calls[0][0]).toBe("http://localhost:8000/auth/register");
  });
  it("失敗時はステータスに応じた文のErrorを投げる", async () => {
    stubFetch(401);
    await expect(requestAuthentication("login", VALID_CREDENTIALS)).rejects.toThrow("違います");
    stubFetch(429);
    await expect(requestAuthentication("login", VALID_CREDENTIALS)).rejects.toThrow("しばらく");
  });
});

describe("requestCurrentUser", () => {
  it("ログイン中ならユーザーを返す", async () => {
    stubFetch(200, { id: 1, email: "taro@gmail.com" });
    expect((await requestCurrentUser())?.id).toBe(1);
  });
  it("未ログイン(401)は null", async () => {
    stubFetch(401);
    expect(await requestCurrentUser()).toBeNull();
  });
  it("401以外の失敗はErrorを投げる", async () => {
    stubFetch(500);
    await expect(requestCurrentUser()).rejects.toThrow();
  });
});

describe("requestLogout", () => {
  it("成功(204)なら何も返さない", async () => {
    stubFetch(204);
    await expect(requestLogout()).resolves.toBeUndefined();
  });
  it("失敗時はErrorを投げる", async () => {
    stubFetch(500);
    await expect(requestLogout()).rejects.toThrow();
  });
});
