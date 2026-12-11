# 全体
ブラウザ → Next.js(:3000、画面)。ブラウザから FastAPI(:8000)へ Cookie 付きで通信し、FastAPI が為替レートAPIと PostgreSQL を使う。

# frontend
| ディレクトリ | 役割 |
|---|---|
| `app/` | ページ(利益計算、`/login`、`/register`) |
| `components/` | 画面の部品とログイン状態の共有 |
| `lib/` | API通信、入力検証、画面に依存しない処理 |

理由: 画面と処理を分け、処理だけを単体テストするため。

# backend
| ディレクトリ | 役割 |
|---|---|
| `app/api/` | 入力の検証、依存の組み立て、例外からHTTP応答への変換、設定の読み込み |
| `app/domain/` | 利益、経費、通貨換算、認証のロジック |
| `app/infra/` | 為替APIの呼び出しとキャッシュ、PostgreSQLへの保存 |

- `domain` は他の層をimportせず、為替取得と保存はProtocol越しに呼ぶ。理由: 実装を差し替えられ、外部通信なしでテストできるため。

# 共有
- `shared/auth_rules.json`: メールとパスワードの受付ルール。理由: frontend と backend の検証のずれをテストで検出するため。
