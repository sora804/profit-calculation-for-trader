優先度高
db設計

設計
アーキテクチャ


# ログイン機能 todo

## ① 決定(要判断)
決定済みの内容と理由は `docs/designDocument.md` の「ログイン」を参照。
- [x] メール保存方法(要件の「ハッシュ化」だと再設定メールを送れない)
- [ ] スプレッドシート連携とログインの関係(Google OAuthが要るか。「ソーシャルログインなし」と矛盾の可能性)
- [x] ログイン必須の範囲(利益計算も必須か、保存・履歴のみか)
- [ ] 新規登録時のメール所有確認の有無
- [x] フロントとバックのドメイン構成(同一サイトか別か)
- [x] セッション保存先(DB or Redis)
- [ ] メール送信手段(SMTP、SendGrid等)
- [ ] 数値の既定値(パスワード強度、セッション期限、試行制限は決定済み。コード桁数と期限は再設定の実装時)
- [ ] 再設定方式(コード入力 or リンク)

## ② ドキュメント
- [ ] definingRequirements.md のログイン節に決定内容を反映
- [ ] tech.md にメール送信・ハッシュ方式の選定理由を追記
- [ ] DB設計(users、sessions、再設定コード)
- [ ] architecture.md を書く
- [x] designDocument.md にログインの処理の流れを追加

## ③ バックエンド実装(各クラス1目的、テスト同時)
- [x] PasswordHasher
- [x] SessionIdGenerator
- [x] SessionStore(interface化)
- [x] CookieSettings
- [x] LoginRateLimiter
- [x] GmailAddressValidator
- [ ] ResetCodeStore
- [ ] MailSender(interface化)
- [x] API(/auth/register /auth/login /auth/logout /auth/me)。認証はDependsで共通化
- [ ] 再設定系API(ResetCodeStore、MailSender の決定後)

## ④ フロントエンド実装
- [x] ログイン、登録の画面(再設定は未着手。コード欄は autocomplete="one-time-code")
- [x] fetch共通化(credentials: "include")
- [x] GET /me でログイン状態確認(利益計算はログイン不要のため、未ログインでも遷移させず案内のみ)

## ⑤ テスト
- [ ] 正常系(登録、ログイン、期限内アクセス、ログアウトは済。再設定が残り)
- [ ] 異常系(誤パスワード、Gmail以外、期限切れ、存在しないセッション、コード誤り、試行制限超過)
- [ ] run-alltests で全件確認

[要件定義]
