import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth_router import router as auth_router
from app.api.profit_router import router as profit_router

DEFAULT_ALLOWED_ORIGINS = "http://localhost:3000"


def read_allowed_origins() -> list[str]:
    """CORSで許可するフロントのオリジンを環境変数 ALLOWED_ORIGINS(カンマ区切り)から読む。返り値: オリジンの配列"""
    raw_origins = os.environ.get("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS)
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


def create_app() -> FastAPI:
    """FastAPIアプリを組み立てる。返り値: FastAPI"""
    app = FastAPI(title="越境EC利益計算API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=read_allowed_origins(),
        allow_credentials=True,  # フロントが credentials: "include" で送るため
        allow_methods=["POST", "GET"],
        allow_headers=["Content-Type"],
    )
    app.include_router(profit_router)
    app.include_router(auth_router)
    return app


app = create_app()
