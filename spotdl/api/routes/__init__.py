"""API route modules."""

from spotdl.api.routes.songs import router as songs_router
from spotdl.api.routes.download import router as download_router
from spotdl.api.routes.settings import router as settings_router
from spotdl.api.routes.system import router as system_router

__all__ = [
    "songs_router",
    "download_router",
    "settings_router",
    "system_router",
]
