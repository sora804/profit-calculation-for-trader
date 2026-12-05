優先度高
db設計

設計
アーキテクチャ


# ログイン機能 todo

## ① 決定(要判断)
- [ ] メール保存方法(要件の「ハッシュ化」だと再設定メールを送れない)
- [ ] スプレッドシート連携とログインの関係(Google OAuthが要るか。「ソーシャルログインなし」と矛盾の可能性)
- [ ] ログイン必須の範囲(利益計算も必須か、保存・履歴のみか)
- [ ] 新規登録時のメール所有確認の有無
- [ ] フロントとバックのドメイン構成(同一サイトか別か)
- [ ] セッション保存先(DB or Redis)
- [ ] メール送信手段(SMTP、SendGrid等)
- [ ] 数値の既定値(パスワード強度、セッション期限、コード桁数と期限、試行制限)
- [ ] 再設定方式(コード入力 or リンク)

## ② ドキュメント
- [ ] definingRequirements.md のログイン節に決定内容を反映
- [ ] tech.md にメール送信・ハッシュ方式の選定理由を追記
- [ ] DB設計(users、sessions、再設定コード)
- [ ] architecture.md を書く
- [ ] designDocument.md にログインの処理の流れを追加

## ③ バックエンド実装(各クラス1目的、テスト同時)
- [ ] PasswordHasher
- [ ] SessionIdGenerator
- [ ] SessionStore(interface化)
- [ ] CookieSettings
- [ ] LoginRateLimiter
- [ ] GmailAddressValidator
- [ ] ResetCodeStore
- [ ] MailSender(interface化)
- [ ] API(/register /login /logout /me 再設定系)。認証はDependsで共通化

## ④ フロントエンド実装
- [ ] ログイン、登録、再設定の画面(コード欄は autocomplete="one-time-code")
- [ ] fetch共通化(credentials: "include")
- [ ] GET /me でログイン状態確認、未ログイン時は遷移

## ⑤ テスト
- [ ] 正常系(登録、ログイン、期限内アクセス、ログアウト、再設定)
- [ ] 異常系(誤パスワード、Gmail以外、期限切れ、存在しないセッション、コード誤り、試行制限超過)
- [ ] run-alltests で全件確認

[要件定義]
