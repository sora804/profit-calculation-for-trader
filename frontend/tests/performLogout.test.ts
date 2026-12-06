import { afterEach, describe, expect, it, vi } from "vitest";
import { performLogout } from "@/lib/performLogout";

const NO_BODY_STATUS = 204;

afterEach(() => vi.unstubAllGlobals());

describe("performLogout", () => {
  it("成功(204)なら成功とエラーなしを返す", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: NO_BODY_STATUS })));
    expect(await performLogout()).toEqual({ errorMessages: [], hasSucceeded: true });
  });
  it("サーバーが失敗を返したら失敗として扱い、文を返す", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}", { status: 500 })));
    const outcome = await performLogout();
    expect(outcome.hasSucceeded).toBe(false);
    expect(outcome.errorMessages).toHaveLength(1);
  });
  it("通信自体が失敗しても失敗として扱う", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const outcome = await performLogout();
    expect(outcome.hasSucceeded).toBe(false);
    expect(outcome.errorMessages).toHaveLength(1);
  });
});
