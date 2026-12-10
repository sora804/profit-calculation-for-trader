import type { NextConfig } from "next";
import { buildSecurityHeaders } from "./lib/securityHeaders";

const ALL_PATHS = "/:path*";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  devIndicators: false, // 開発中の左下のNext.jsアイコンを消す(エラー表示は残る)
  poweredByHeader: false, // 使用中のフレームワークを応答ヘッダーで教えないため
  /** 全パスにセキュリティヘッダーを付ける。返り値: パスとヘッダーの対応の配列 */
  async headers() {
    return [{ source: ALL_PATHS, headers: buildSecurityHeaders() }];
  },
};

export default nextConfig;
