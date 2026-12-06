const DEFAULT_API_BASE_URL = "http://localhost:8000";

export const HTTP_STATUS = {
  unauthorized: 401,
  conflict: 409,
  unprocessableContent: 422,
  tooManyRequests: 429,
  serviceUnavailable: 503,
} as const;

export type HttpMethod = "GET" | "POST";

/**
 * バックエンドのURLを組み立てる。URLの決め方を1か所にまとめるため(横断的関心事)。
 * @param path "/" から始まるAPIのパス
 * @returns 完全なURL(ベースは環境変数 NEXT_PUBLIC_API_BASE_URL、既定は localhost:8000)
 */
export function buildApiUrl(path: string): string {
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
  return `${apiBaseUrl}${path}`;
}

/**
 * バックエンドへJSONで送る共通のfetch。Cookieを送受信するため credentials を include にする。
 * @param path "/" から始まるAPIのパス
 * @param method HTTPメソッド
 * @param body JSONで送る中身。無ければ送らない
 * @returns Response(失敗の判定は呼び出し側で行う)
 */
export function fetchJson(path: string, method: HttpMethod, body?: unknown): Promise<Response> {
  const hasBody = body !== undefined;
  return fetch(buildApiUrl(path), {
    method,
    headers: hasBody ? { "Content-Type": "application/json" } : undefined,
    credentials: "include",
    body: hasBody ? JSON.stringify(body) : undefined,
  });
}
