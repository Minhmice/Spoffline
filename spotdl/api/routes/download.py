"""Download API routes."""

import io
import json
import logging
import re
import time
import zipfile
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse, Response
from pydantic import BaseModel

logger = logging.getLogger(__name__)

from spotdl.download.progress_handler import ProgressHandler
from spotdl.types.song import Song
from spotdl.utils.config import (
    DEFAULT_OUTPUT_FILE_TEMPLATE,
    DEFAULT_OUTPUT_PLAYLIST_ORDER_TEMPLATE,
)

from spotdl.api.log_stream import (
    QueueLogHandler,
    current_log_client_id,
    get_or_create_log_queue,
)
from spotdl.api.state import ApplicationState, app_state, get_current_state
from spotdl.api.ws import Client, get_client


router = APIRouter()

# Set by Downloader.search_and_download on failure; must match
# spotdl.download.downloader.SPOTDL_LAST_FAILURE_ATTR.
_SPOTDL_LAST_FAILURE_DETAIL = "_spotdl_last_failure_detail"

# Characters unsafe in folder names (Windows / general filesystem)
_FOLDER_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _sanitize_folder_name(name: str) -> str:
    s = _FOLDER_UNSAFE.sub("", name).strip() or "Unknown Album"
    return s[:200].rstrip(".")


@router.post("/api/download/url")
async def download_url(
    url: str,
    list_position: Optional[int] = None,
    list_length: Optional[int] = None,
    list_name: Optional[str] = None,
    client: Client = Depends(get_client),
    state: ApplicationState = Depends(get_current_state),
) -> Optional[str]:
    """Download songs using Song url. Logs are streamed to /api/logs/stream.

    Optional query params ``list_position``, ``list_length``, ``list_name`` (1-based index,
    total count, playlist title) select playlist-order filenames and optional folder name.
    """
    web_out = state.web_settings.get("web_output_dir") or "./downloads"
    root = Path(web_out).resolve()
    root.mkdir(parents=True, exist_ok=True)

    client.downloader.progress_handler = ProgressHandler(
        simple_tui=True,
        update_callback=client.song_update,
    )

    # Log streaming: ensure queue exists and attach handler for this client
    get_or_create_log_queue(client.client_id)
    token = current_log_client_id.set(client.client_id)
    log_handler = QueueLogHandler()
    log_handler.setFormatter(
        logging.Formatter("[%(asctime)s] %(levelname)s: %(name)s: %(message)s", datefmt="%H:%M:%S")
    )
    root_logger = logging.getLogger()
    root_logger.addHandler(log_handler)
    try:
        song = Song.from_url(url)
        use_playlist_order = (
            list_position is not None
            and list_length is not None
            and int(list_length) > 0
            and int(list_position) > 0
        )
        if use_playlist_order:
            song.list_position = int(list_position)
            song.list_length = int(list_length)
            if list_name and list_name.strip():
                song.list_name = list_name.strip()
            folder_src = list_name.strip() if (list_name and list_name.strip()) else (
                song.list_name or song.album_name or "Unknown Album"
            )
            album_name = _sanitize_folder_name(folder_src)
            file_template = DEFAULT_OUTPUT_PLAYLIST_ORDER_TEMPLATE
        else:
            album_name = _sanitize_folder_name(song.album_name or "Unknown Album")
            file_template = DEFAULT_OUTPUT_FILE_TEMPLATE
        base = root / album_name
        base.mkdir(parents=True, exist_ok=True)
        client.downloader.settings["output"] = str(base / file_template)
        logger.debug(
            "[download] starting pool_download for %s (download_url unset is normal "
            "for open.spotify.com track URLs)",
            song.display_name,
        )
        song_out, path = await client.downloader.pool_download(song)
        if path is None:
            per_song = getattr(song_out, _SPOTDL_LAST_FAILURE_DETAIL, None)
            _errs = getattr(client.downloader, "errors", [])
            _last_global = _errs[-1] if _errs else None
            logger.warning(
                "[download] pool_download returned None song=%s per_song_detail=%s "
                "last_global_error=%s",
                song_out.display_name,
                per_song,
                _last_global,
            )
            # #region agent log
            try:
                _log = {"timestamp": time.time(), "location": "download.py:download_url", "message": "path is None", "data": {"song_name": song_out.name, "per_song": (per_song or "")[:800], "downloader_errors": [e[:400] for e in _errs[-5:]]}, "hypothesisId": "C"}
                _debug_log = Path(__file__).resolve().parents[3] / ".cursor" / "debug.log"
                _debug_log.parent.mkdir(parents=True, exist_ok=True)
                with open(_debug_log, "a", encoding="utf-8") as _f:
                    _f.write(json.dumps(_log, ensure_ascii=False) + "\n")
            except Exception:
                pass
            # #endregion
            state.logger.error(
                "Failure downloading %s: %s",
                song_out.display_name,
                per_song or _last_global or "(no detail)",
            )
            detail = f"Error downloading: {song_out.name}"
            if per_song:
                detail += f". {per_song}"
            elif _last_global:
                detail += f". {_last_global}"
            raise HTTPException(status_code=500, detail=detail)
        # Return plain text path so frontend gets path without JSON quotes
        path_str = str(path.absolute())
        return PlainTextResponse(content=path_str)
    except HTTPException:
        raise
    except Exception as exception:
        logger.exception("Error downloading (unexpected): %r", exception)
        raise HTTPException(
            status_code=500,
            detail=f"Error downloading: {exception!r}",
        ) from exception
    finally:
        root_logger.removeHandler(log_handler)
        current_log_client_id.reset(token)
        q = app_state.log_queues.get(client.client_id)
        if q:
            await q.put(None)


def _normalize_file_param(file: str) -> str:
    """Strip optional surrounding quotes so paths from JSON-encoded responses work."""
    s = (file or "").strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1].strip()
    return s


@router.get("/api/download/file")
async def download_file(
    file: str,
    client: Client = Depends(get_client),
    state: ApplicationState = Depends(get_current_state),
):
    """Download file using path (must be under web_output_dir)."""
    expected_base = _get_expected_base(state, client)
    fmt = client.downloader_settings.get("format", "mp3")
    raw = _normalize_file_param(file)
    if not raw:
        raise HTTPException(status_code=400, detail="Invalid download path.")
    p = Path(raw).resolve()
    try:
        if not p.is_file():
            logger.warning(
                "[download/file] 404 path=%s resolved=%s expected_base=%s exists=%s",
                file[:80] + "..." if len(file) > 80 else file,
                p,
                expected_base,
                p.parent.exists(),
            )
            raise HTTPException(
                status_code=404,
                detail=f"File not found: {p.name} (path under {expected_base})",
            )
        p.relative_to(expected_base)
    except (ValueError, OSError) as e:
        logger.debug("[download/file] path rejected: %s", e)
        raise HTTPException(status_code=400, detail="Invalid download path.") from None
    if not str(p).lower().endswith(fmt.lower()):
        raise HTTPException(status_code=400, detail="Invalid file type.")
    return FileResponse(str(p), filename=p.name)


class ZipRequest(BaseModel):
    """Request body for ZIP download: list of absolute file paths."""

    paths: List[str]


def _get_expected_base(state: ApplicationState, client: Client) -> Path:
    """Return the allowed base path for download files (resolved)."""
    web_out = state.web_settings.get("web_output_dir") or "./downloads"
    return Path(web_out).resolve()


@router.post("/api/download/zip")
async def download_zip(
    body: ZipRequest,
    client: Client = Depends(get_client),
    state: ApplicationState = Depends(get_current_state),
) -> Response:
    """Create a ZIP of the given file paths (must be under web_output_dir) and return it."""
    expected_base = _get_expected_base(state, client)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for raw_path in body.paths:
            normalized = _normalize_file_param(raw_path)
            if not normalized:
                continue
            p = Path(normalized).resolve()
            try:
                if not p.is_file():
                    continue
                # Normalized check: file must be under expected_base
                p.relative_to(expected_base)
            except (ValueError, OSError):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid path for ZIP (must be under {expected_base!s})",
                ) from None
            zf.write(p, p.name)
    buf.seek(0)
    return Response(
        content=buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=album.zip"},
    )
