"""
Web server: re-exports from spotdl.api and keeps static/mime helpers.
"""

import mimetypes

from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from spotdl.api import (
    ApplicationState,
    Client,
    app_state,
    create_router,
    get_client,
    get_current_state,
    websocket_endpoint,
)

__all__ = [
    "ALLOWED_ORIGINS",
    "SPAStaticFiles",
    "Client",
    "ApplicationState",
    "router",
    "app_state",
    "get_current_state",
    "get_client",
    "websocket_endpoint",
    "fix_mime_types",
]

ALLOWED_ORIGINS = [
    "http://localhost:8800",
    "http://127.0.0.1:8800",
    "https://localhost:8800",
    "https://127.0.0.1:8800",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]


class SPAStaticFiles(StaticFiles):
    """Serve static files; 404 falls back to index.html."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response(path, scope)
        if response.status_code == 404:
            response = await super().get_response(".", scope)
        response.headers.setdefault(
            "Cache-Control", "max-age=0, no-cache, no-store, must-revalidate"
        )
        response.headers.setdefault("Pragma", "no-cache")
        response.headers.setdefault("Expires", "0")
        return response


router = create_router()


def fix_mime_types():
    """Fix incorrect mimetypes registry (e.g. Windows)."""
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("text/css", ".css")
    mimetypes.add_type("image/svg+xml", ".svg")
    mimetypes.add_type("text/html", ".html")
