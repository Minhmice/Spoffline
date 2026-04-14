"""
REST and WebSocket API for spotDL web mode.
"""

from spotdl.api.state import (
    ApplicationState,
    app_state,
    get_current_state,
)
from spotdl.api.ws import Client, get_client, websocket_endpoint
from spotdl.api.app import create_router

__all__ = [
    "ApplicationState",
    "app_state",
    "get_current_state",
    "Client",
    "get_client",
    "websocket_endpoint",
    "create_router",
]
