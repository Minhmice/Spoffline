"""Settings API routes."""

import argparse
from typing import Any, Dict

from fastapi import APIRouter, Depends

from spotdl.download.downloader import Downloader
from spotdl.types.options import (
    DownloaderOptionalOptions,
    DownloaderOptions,
)
from spotdl.utils.arguments import create_parser

from spotdl.api.state import ApplicationState, app_state, get_current_state
from spotdl.api.ws import Client, get_client


router = APIRouter()


@router.get("/api/settings")
def get_settings(client: Client = Depends(get_client)) -> DownloaderOptions:
    """Get client settings."""
    return client.downloader_settings


@router.post("/api/settings/update")
def update_settings(
    settings: DownloaderOptionalOptions,
    client: Client = Depends(get_client),
    state: ApplicationState = Depends(get_current_state),
) -> DownloaderOptions:
    """Update client settings and re-initialize downloader."""
    settings_cpy = client.downloader_settings.copy()
    settings_cpy.update({k: v for k, v in settings.items() if v is not None})  # type: ignore
    state.logger.info(f"Applying settings: {settings_cpy}")
    new_settings = DownloaderOptions(**settings_cpy)  # type: ignore
    client.downloader_settings = new_settings
    client.downloader = Downloader(new_settings, loop=state.loop)
    return new_settings


@router.get("/api/options_model")
def get_options() -> Dict[str, Any]:
    """Get options model (possible settings)."""
    parser = create_parser()
    forbidden_actions = [
        "help", "operation", "version", "config", "user_auth",
        "client_id", "client_secret", "auth_token", "cache_path",
        "no_cache", "cookie_file", "ffmpeg", "archive", "host", "port",
        "keep_alive", "enable_tls", "key_file", "cert_file", "ca_file",
        "allowed_origins",         "web_use_output_dir", "web_output_dir", "api_only",
        "keep_sessions", "log_level", "simple_tui", "headless",
        "download_ffmpeg", "generate_config", "check_for_updates",
        "profile", "version",
    ]
    options = {}
    for action in parser._actions:  # pylint: disable=protected-access
        if action.dest in forbidden_actions:
            continue
        default = app_state.downloader_settings.get(action.dest, None)
        choices = list(action.choices) if action.choices else None
        type_name = ""
        if action.type is not None:
            if hasattr(action.type, "__objclass__"):
                type_name = action.type.__objclass__.__name__  # type: ignore
            else:
                type_name = action.type.__name__  # type: ignore
        if isinstance(action, argparse._StoreConstAction):  # pylint: disable=protected-access
            type_name = "bool"
        if choices is not None and action.nargs == "*":
            type_name = "list"
        options[action.dest] = {
            "type": type_name,
            "choices": choices,
            "default": default,
            "help": action.help,
        }
    return options
