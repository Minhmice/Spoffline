"""System and version API routes."""

from pathlib import Path
import shutil

from fastapi import APIRouter

from spotdl._version import __version__
from spotdl.utils.config import get_spotdl_path
from spotdl.utils.github import RateLimitError, get_latest_version, get_status

from spotdl.api.state import app_state

router = APIRouter()


@router.get("/api/version", response_model=None)
def version() -> str:
    """Get the current version."""
    return __version__


@router.on_event("shutdown")
async def shutdown_event():
    """Called when the server is shutting down."""
    if (
        not app_state.web_settings["keep_sessions"]
        and not app_state.web_settings["web_use_output_dir"]
        and not app_state.web_settings.get("web_output_dir")
    ):
        app_state.logger.info("Removing sessions directories")
        sessions_dir = Path(get_spotdl_path(), "web/sessions")
        if sessions_dir.exists():
            shutil.rmtree(sessions_dir)


@router.get("/api/check_update")
def check_update() -> bool:
    """Check for update."""
    try:
        _, ahead, _ = get_status(__version__, "master")
        if ahead > 0:
            return True
    except RuntimeError:
        latest_version = get_latest_version()
        latest_tuple = tuple(latest_version.replace("v", "").split("."))
        current_tuple = tuple(__version__.split("."))
        if latest_tuple > current_tuple:
            return True
    except RateLimitError:
        return False
    return False
