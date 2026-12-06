import { describe, expect, it } from "vitest";
import { buildSecurityHeaders } from "@/lib/securityHeaders";

function findHeaderValue(key: string): string | undefined {
  return buildSecurityHeaders().find((header) => header.key === key)?.value;
}

describe("buildSecurityHeaders", () => {
  it("他サイトへの埋め込みを禁止する", () => {
    expect(findHeaderValue("Content-Security-Policy")).toContain("frame-ancestors 'none'");
    expect(findHeaderValue("X-Frame-Options")).toBe("DENY");
  });
  it("型の推測を禁止する", () => expect(findHeaderValue("X-Content-Type-Options")).toBe("nosniff"));
  it("リファラーを制限する", () => expect(findHeaderValue("Referrer-Policy")).toBe("strict-origin-when-cross-origin"));
  it("使わない機能を無効にする", () => {
    const policy = findHeaderValue("Permissions-Policy");
    expect(policy).toContain("camera=()");
    expect(policy).toContain("microphone=()");
  });
  it("同じキーを重複させない", () => {
    const keys = buildSecurityHeaders().map((header) => header.key);
    expect(new Set(keys).size).toBe(keys.length);
  });
  it("値が空のヘッダーは無い", () => {
    expect(buildSecurityHeaders().every((header) => header.value.trim() !== "")).toBe(true);
  });
});
