"""
FastAPI app and router assembly.
"""

from fastapi import APIRouter

from spotdl.api.ws import websocket_endpoint
from spotdl.api.log_stream import router as log_stream_router
from spotdl.api.routes import (
    songs_router,
    download_router,
    settings_router,
    system_router,
)


def create_router() -> APIRouter:
    """Create the main API router with all routes and WebSocket."""
    router = APIRouter()
    router.websocket("/api/ws")(websocket_endpoint)
    router.include_router(songs_router)
    router.include_router(system_router)
    router.include_router(download_router)
    router.include_router(settings_router)
    router.include_router(log_stream_router)
    return router
