"""
Application state for the web API.
"""

import asyncio
import logging
from typing import Any, Dict, TYPE_CHECKING

from spotdl.types.options import DownloaderOptions, WebOptions

if TYPE_CHECKING:
    from spotdl.api.ws import Client


class ApplicationState:
    """
    Class that holds the application state.
    """

    api: Any = None
    server: Any = None
    loop: asyncio.AbstractEventLoop
    web_settings: WebOptions
    downloader_settings: DownloaderOptions
    clients: Dict[str, "Client"] = {}
    logger: logging.Logger
    # Log streaming: client_id -> asyncio.Queue (str or None sentinel)
    log_queues: Dict[str, asyncio.Queue] = {}


app_state: ApplicationState = ApplicationState()


def get_current_state() -> ApplicationState:
    """Get the current state of the application."""
    return app_state
