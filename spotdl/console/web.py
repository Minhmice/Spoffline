"""
Web module for the console.
"""

import asyncio
import logging
import os
import sys
import tempfile
import webbrowser
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from uvicorn import Config, Server

from spotdl._version import __version__
from spotdl.types.options import DownloaderOptions, WebOptions
from spotdl.utils.config import get_web_ui_path
from spotdl.utils.github import download_github_dir
from spotdl.utils.logging import NAME_TO_LEVEL
from spotdl.utils.web import (
    ALLOWED_ORIGINS,
    SPAStaticFiles,
    app_state,
    fix_mime_types,
    get_current_state,
    router,
)

__all__ = ["web"]

logger = logging.getLogger(__name__)


def web(web_settings: WebOptions, downloader_settings: DownloaderOptions):
    """
    Run the web server.

    ### Arguments
    - web_settings: Web server settings.
    - downloader_settings: Downloader settings.
    """

    # Apply the fix for mime types
    fix_mime_types()

    # Set up the app loggers
    uvicorn_logger = logging.getLogger("uvicorn")
    uvicorn_logger.propagate = False

    spotipy_logger = logging.getLogger("spotipy")
    spotipy_logger.setLevel(logging.NOTSET)

    # Initialize the web server settings
    app_state.web_settings = web_settings
    app_state.logger = uvicorn_logger

    # Create the event loop
    app_state.loop = (
        asyncio.new_event_loop()
        if sys.platform != "win32"
        else asyncio.ProactorEventLoop()  # type: ignore
    )

    downloader_settings["simple_tui"] = True

    api_only = web_settings.get("api_only", False)

    # API-only: use temp dir so files are for browser download only, not stored on host
    # Non API-only: use dedicated download dir
    if api_only:
        web_settings["web_output_dir"] = (
            web_settings.get("web_output_dir")
            or str(Path(tempfile.gettempdir()) / "spotdl-web")
        )
    else:
        web_settings["web_output_dir"] = web_settings.get("web_output_dir") or "./downloads"

    # Static UI: custom path, else cached GitHub dist (spotdl/web-ui); skip if api_only (use Next.js web-app).
    web_app_dir = None
    if not api_only:
        if web_settings["web_gui_location"]:
            web_app_dir = Path(web_settings["web_gui_location"]).resolve()
            logger.info("Using custom web app location: %s", web_app_dir)
        else:
            web_app_dir = get_web_ui_path()
            dist_dir = web_app_dir / "dist"
            if (
                not dist_dir.exists() or web_settings["force_update_gui"]
            ):
                if web_settings["web_gui_repo"] is None:
                    gui_repo = "https://github.com/spotdl/web-ui/tree/master/dist"
                else:
                    gui_repo = web_settings["web_gui_repo"]
                logger.info("Updating web app from %s", gui_repo)
                download_github_dir(
                    gui_repo,
                    output_dir=str(web_app_dir),
                )
                web_app_dir = Path(os.path.join(web_app_dir, "dist")).resolve()
            else:
                logger.info(
                    "Using cached web app. To update use the `--force-update-gui` flag."
                )
                web_app_dir = Path(os.path.join(web_app_dir, "dist")).resolve()

    app_state.api = FastAPI(
        title="spotDL",
        description="Download music from Spotify",
        version=__version__,
        dependencies=[Depends(get_current_state)],
    )

    app_state.api.include_router(router)

    # Add the CORS middleware (allow Next.js and any localhost/127.0.0.1)
    origins = list(ALLOWED_ORIGINS)
    if web_settings.get("allowed_origins"):
        origins = origins + list(web_settings["allowed_origins"] or [])
    app_state.api.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    if not api_only and web_app_dir is not None:
        app_state.api.mount(
            "/",
            SPAStaticFiles(directory=web_app_dir, html=True),
            name="static",
        )
    elif api_only:
        web_settings["keep_alive"] = True
        logger.info("API-only mode: no static files. Frontend at http://localhost:3000")

    protocol = "http"
    config = Config(
        app=app_state.api,
        host=web_settings["host"],
        port=web_settings["port"],
        workers=1,
        log_level=NAME_TO_LEVEL[downloader_settings["log_level"]],
        loop=app_state.loop,  # type: ignore
    )
    if web_settings["enable_tls"]:
        logger.info("Enabeling TLS")
        protocol = "https"
        config.ssl_certfile = web_settings["cert_file"]
        config.ssl_keyfile = web_settings["key_file"]
        config.ssl_ca_certs = web_settings["ca_file"]

    app_state.server = Server(config)

    # Add YouTube as fallback provider for web so "video not available" can try another source
    ap = list(downloader_settings.get("audio_providers") or [])
    if "youtube" not in ap and any(p in ap for p in ("youtube-music", "youtube_music")):
        ap = ap + ["youtube"]
        downloader_settings = {**downloader_settings, "audio_providers": ap}
    app_state.downloader_settings = downloader_settings

    if not api_only:
        browser_host = "127.0.0.1" if web_settings["host"] == "0.0.0.0" else web_settings["host"]
        webbrowser.open(f"{protocol}://{browser_host}:{web_settings['port']}/")

    logger.info("Files will be saved to: %s", web_settings["web_output_dir"])
    logger.info("Starting web server")

    # Start the web server
    app_state.loop.run_until_complete(app_state.server.serve())
