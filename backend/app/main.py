from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.app_settings import AppSettings
from app.api.auth_router import router as auth_router
from app.api.env_file_loader import DEFAULT_ENV_FILE_PATH, load_env_file
from app.api.error_handlers import register_error_handlers
from app.api.profit_router import router as profit_router


def create_app() -> FastAPI:
    """FastAPIアプリを組み立てる。返り値: FastAPI"""

    app = FastAPI(title="越境EC利益計算API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=AppSettings.from_environment().allowed_origins,
        allow_credentials=True,  # フロントが credentials: "include" で送るため
        allow_methods=["POST", "GET"],
        allow_headers=["Content-Type"],
    )
    register_error_handlers(app)
    app.include_router(profit_router)
    app.include_router(auth_router)
    return app


# create_app が環境変数を読むため、その前に .env を読み込む
load_env_file(DEFAULT_ENV_FILE_PATH)
app = create_app()
