---
name: run-localserver
description: ローカル開発用に、バックエンド(FastAPI)とフロントエンド(Next.js)の2つのサーバーを起動する手順。サーバーの起動、ローカルでの動作確認を頼まれたときに使う。
---

# ローカルサーバーの起動

結論: ターミナルを2つ開き、片方でバックエンド(:8000)、もう片方でフロントエンド(:3000)を起動して、ブラウザで http://localhost:3000 を開く。コマンドはPowerShell用。

## 構成

```
ブラウザ ──▶ Next.js（:3000、画面） ──fetch──▶ FastAPI（:8000、利益計算と為替換算）
```

- 2つ起動する理由: 画面と処理が別々のプログラムのため。
- ブラウザから :8000 へ直接通信する。そのためバックエンドはCORSで :3000 を許可している(`backend/app/main.py` の `ALLOWED_ORIGINS`、既定は `http://localhost:3000`)。`rewrites` による転送は使っていない。

## 手順

### 0. 部品のインストール（初回と、依存パッケージが変わったときだけ）

```powershell
cd "C:\Users\sorat\project\profit calculation for trader\frontend"
npm install
```

- バックエンドは不要。`uv run` が必要な部品を自動でそろえるため。
- 初回は `backend` と `frontend` のそれぞれで、`.env` がなければ `Copy-Item .env.example .env` を実行する。理由: `.env` はGitに入らないため。ない場合は既定値で動く。

### 1. ターミナル①: バックエンド（ポート8000）

```powershell
cd "C:\Users\sorat\project\profit calculation for trader\backend"
uv run python -m uvicorn app.main:app --reload
```

| 部分 | 意味と理由 |
| --- | --- |
| `uv run python -m uvicorn` | `uv run uvicorn` と書かないのは、パスに空白があると「uv trampoline failed」で起動できないため |
| `app.main:app` | `app/main.py` の `app` を起動する指定 |
| `--reload` | コードを保存すると自動で再起動する |

### 2. ターミナル②: フロントエンド（ポート3000）

```powershell
cd "C:\Users\sorat\project\profit calculation for trader\frontend"
npm run dev
```

- バックエンドを先に起動する理由: 画面を開いた直後の通信が失敗しにくくなるため。

### 3. 確認

http://localhost:3000 を開き、仕入れと販売を入力して「利益計算する」を押す。結果画面に利益が出れば成功。

### 4. 停止

それぞれのターミナルで `Ctrl + C` を押す。

## 環境変数（任意）

- `backend/.env` と `frontend/.env` に書くと自動で読み込まれる。バックエンドは `app/api/env_file_loader.py`、フロントはNext.jsが読む。設定済みの環境変数が優先。
- 変更後はサーバーを再起動する。理由: 読み込みは起動時のため。

| 変数 | 設定先 | 意味 |
| --- | --- | --- |
| `ALLOWED_ORIGINS` | バックエンド | CORSで許可するフロントのオリジン(カンマ区切り)。既定 `http://localhost:3000` |
| `NEXT_PUBLIC_API_BASE_URL` | フロントエンド | バックエンドのURL。既定 `http://localhost:8000` |

- フロントを :3000 以外で動かすとCORSで拒否される。そのときは `ALLOWED_ORIGINS` にそのURLを足す。
- 為替レートは外部API(`open.er-api.com`)から取得するため、計算にはインターネット接続が必要。

## Claudeが起動する場合

- 2つのコマンドは、それぞれ別のツール呼び出しで `run_in_background` を使う。理由: サーバーは自分では終了しないため。
- 起動後、http://localhost:8000/docs と http://localhost:3000 が応答することを確かめてから報告する。理由: コマンドを実行しただけでは、起動に成功したか分からないため。
- フロントは起動に十数秒かかる。繋がらなければ少し待って再確認する。

## うまく動かないとき

| 症状 | 対処 |
| --- | --- |
| 画面で通信エラーが出る | バックエンドが動いているか確認する。http://localhost:8000/docs が開けば起動している |
| ブラウザのコンソールにCORSエラー | フロントのURLが `ALLOWED_ORIGINS` に含まれているか確認する |
| 計算で503 | 為替APIに接続できていない。ネットワークを確認する |
| 計算で422 | 入力の通貨コードが為替APIで未対応。通貨を確認する |
| ポートが使用中と出る | 以前起動したサーバーが残っていないか確認する。Next.jsは別の番号で起動することがあるので、表示されたURLを開く |
