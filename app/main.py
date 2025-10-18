"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router
from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="HDF Viewer API",
        description="API service for browsing and exporting content from local HDF5 files.",
        version="1.0.0",
        contact={
            "name": "HDF Viewer",
            "url": "https://example.com",
        },
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
        if not settings.api_key
        else ["*"],
    )

    app.include_router(api_router)

    @app.get("/", tags=["HDF Viewer"], summary="Welcome message")
    async def index() -> dict[str, str]:
        return {"message": "HDF Viewer backend is running."}

    return app


app = create_app()
