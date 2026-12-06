export type SecurityHeader = { key: string; value: string };

// 他サイトの枠に埋め込まれて、ログイン画面を偽装・クリックさせられるのを防ぐ
const FRAME_ANCESTORS_NONE = "frame-ancestors 'none'";
// 配信する型をブラウザが推測して、画像などをスクリプトとして実行するのを防ぐ
const NO_CONTENT_TYPE_SNIFFING = "nosniff";
// 他サイトへ移動するとき、URLの詳細(パスなど)を送らない
const REFERRER_ORIGIN_ONLY_CROSS_SITE = "strict-origin-when-cross-origin";
// 使わないブラウザ機能を無効にして、万一スクリプトが混入しても使わせない
const DISABLED_BROWSER_FEATURES = "camera=(), microphone=(), geolocation=()";

/**
 * 全ページに付けるセキュリティ関連のレスポンスヘッダーを返す。
 * 理由: 設定を next.config.ts に直書きせず、テストで内容を確かめられるようにするため。
 * CSPは frame-ancestors だけにしている(script-src などはNext.jsのインラインスクリプトに合わせた調整が要り、動作確認の上で追加する)。
 * @returns キーと値の配列
 */
export function buildSecurityHeaders(): SecurityHeader[] {
  return [
    { key: "Content-Security-Policy", value: FRAME_ANCESTORS_NONE },
    { key: "X-Frame-Options", value: "DENY" }, // frame-ancestors を解釈しない古いブラウザ向け
    { key: "X-Content-Type-Options", value: NO_CONTENT_TYPE_SNIFFING },
    { key: "Referrer-Policy", value: REFERRER_ORIGIN_ONLY_CROSS_SITE },
    { key: "Permissions-Policy", value: DISABLED_BROWSER_FEATURES },
  ];
}
