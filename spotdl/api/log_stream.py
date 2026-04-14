"""
Log streaming: per-client queue and SSE endpoint.
"""

import asyncio
import logging
from contextvars import ContextVar
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from spotdl.api.state import app_state

# Context var set by download route so logging handler knows which client_id to use
current_log_client_id: ContextVar[Optional[str]] = ContextVar(
    "current_log_client_id", default=None
)


class QueueLogHandler(logging.Handler):
    """Pushes log records to the current client's queue (from context var)."""

    def emit(self, record: logging.LogRecord) -> None:
        client_id = current_log_client_id.get()
        if not client_id:
            return
        q = app_state.log_queues.get(client_id)
        if not q:
            return
        try:
            msg = self.format(record)
            asyncio.run_coroutine_threadsafe(q.put(msg), app_state.loop)
        except Exception:
            self.handleError(record)


def get_or_create_log_queue(client_id: str) -> asyncio.Queue:
    """Get or create the log queue for a client."""
    if client_id not in app_state.log_queues:
        app_state.log_queues[client_id] = asyncio.Queue()
    return app_state.log_queues[client_id]


async def log_stream_generator(client_id: str):
    """Async generator that yields SSE lines (data: ...\\n\\n)."""
    queue = get_or_create_log_queue(client_id)
    try:
        while True:
            try:
                msg = await asyncio.wait_for(queue.get(), timeout=1.0)
                if msg is None:
                    break
                # SSE format: "data: <message>\n\n"
                line = msg.replace("\n", " ").replace("\r", "")
                yield f"data: {line}\n\n"
            except asyncio.TimeoutError:
                yield ": ping\n\n"
    finally:
        app_state.log_queues.pop(client_id, None)


router = APIRouter()


@router.get("/api/logs/stream")
async def logs_stream(client_id: Optional[str] = Query(default=None)):
    """SSE endpoint: stream log lines for the given client_id."""
    if not client_id:
        raise HTTPException(status_code=400, detail="client_id is required")
    return StreamingResponse(
        log_stream_generator(client_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
