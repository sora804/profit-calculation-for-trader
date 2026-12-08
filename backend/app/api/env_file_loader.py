from pathlib import Path

from dotenv import load_dotenv

# 起動した場所に左右されないよう、このファイルの位置から backend/.env を指す
DEFAULT_ENV_FILE_PATH = Path(__file__).resolve().parents[2] / ".env"
ENV_FILE_ENCODING = "utf-8-sig"  # Windowsのエディタが付けるBOMがあっても読むため


def load_env_file(env_file_path: Path) -> None:
    """
    .env の値を環境変数に読み込む。env_file_path: .env の場所(Path) / 返り値: なし
    ファイルがなければ何もしない。設定済みの環境変数は上書きしない(本番の設定を優先するため)。
    """

    # 環境変数への読み込み
    load_dotenv(env_file_path, override=False, encoding=ENV_FILE_ENCODING)
