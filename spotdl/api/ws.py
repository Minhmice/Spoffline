"""
WebSocket endpoint and Client state.
"""

import asyncio
from argparse import Namespace
from typing import Any, Dict, Optional, Union

from fastapi import HTTPException, Query, WebSocket, WebSocketDisconnect

from spotdl.download.downloader import Downloader
from spotdl.download.progress_handler import ProgressHandler, SongTracker
from spotdl.types.options import DownloaderOptions
from spotdl.utils.config import DOWNLOADER_OPTIONS, create_settings_type

from spotdl.api.state import app_state, get_current_state


class Client:
    """Holds the client's state and downloader."""

    def __init__(self, websocket: Optional[WebSocket], client_id: str):
        self.downloader_settings = DownloaderOptions(
            **create_settings_type(
                Namespace(config=False),
                dict(app_state.downloader_settings),
                DOWNLOADER_OPTIONS,
            )  # type: ignore
        )
        self.websocket = websocket
        self.client_id = client_id
        self.downloader = Downloader(
            settings=self.downloader_settings, loop=app_state.loop
        )
        self.downloader.progress_handler.web_ui = True

    async def connect(self):
        if self.websocket is None:
            return
        await self.websocket.accept()
        app_state.clients[self.client_id] = self
        app_state.logger.info("Client %s connected", self.client_id)

    async def send_update(self, update: Dict[str, Any]):
        if self.websocket is not None:
            await self.websocket.send_json(update)

    def song_update(self, progress_handler: SongTracker, message: str):
        if self.websocket is None:
            return
        update_message = {
            "song": progress_handler.song.json,
            "progress": progress_handler.progress,
            "message": message,
        }
        asyncio.run_coroutine_threadsafe(
            self.send_update(update_message), app_state.loop
        )

    @classmethod
    def get_instance(cls, client_id: str) -> Optional["Client"]:
        instance = app_state.clients.get(client_id)
        if instance:
            return instance
        app_state.logger.error("Client %s not found", client_id)
        return None

    @classmethod
    def get_or_create_headless(cls, client_id: str) -> "Client":
        """Create and register a headless client (no WebSocket) so download works without WS."""
        instance = app_state.clients.get(client_id)
        if instance:
            return instance
        app_state.logger.info("Creating headless client %s for download", client_id)
        client = cls(websocket=None, client_id=client_id)
        app_state.clients[client_id] = client
        return client


def get_client(client_id: Union[str, None] = Query(default=None)) -> Client:
    if client_id is None:
        raise HTTPException(status_code=400, detail="client_id is required")
    instance = Client.get_instance(client_id)
    if instance is not None:
        return instance
    return Client.get_or_create_headless(client_id)


async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await Client(websocket, client_id).connect()
    try:
        while True:
            await websocket.receive_json()
    except WebSocketDisconnect:
        app_state.clients.pop(client_id, None)
        if (
            len(app_state.clients) == 0
            and app_state.web_settings["keep_alive"] is False
        ):
            app_state.logger.debug(
                "No active connections, waiting 1s before shutting down"
            )
            await asyncio.sleep(1)
            if len(app_state.clients) == 0:
                app_state.logger.info(
                    "Shutting down server, no active connections"
                )
                app_state.server.force_exit = True
                app_state.server.should_exit = True
                await app_state.server.shutdown()
