const DEFAULT_API_BASE_URL = "http://localhost:8000";

/**
 * バックエンドのURLを組み立てる。URLの決め方を1か所にまとめるため(横断的関心事)。
 * @param path "/" から始まるAPIのパス
 * @returns 完全なURL(ベースは環境変数 NEXT_PUBLIC_API_BASE_URL、既定は localhost:8000)
 */
export function buildApiUrl(path: string): string {
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
  return `${apiBaseUrl}${path}`;
}
