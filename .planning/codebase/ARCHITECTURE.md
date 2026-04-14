# Architecture

**Analysis Date:** 2026-04-13

## Pattern Overview

**Overall:** Single Python package (`spotdl`) with a synchronous CLI/programmatic surface, an asyncio-backed download engine, and an optional FastAPI + Uvicorn web stack that reuses the same `Downloader` and route modules.

**Key characteristics:**

- **Two entry surfaces:** `spotdl` script → `console_entry_point` in `spotdl/console/entry_point.py`, and library use via `Spotdl` in `spotdl/__init__.py`.
- **Shared core:** Spotify metadata resolution, `Song` models, and `Downloader` orchestration are shared by CLI and web.
- **Web mode:** `spotdl/console/web.py` constructs `FastAPI`, mounts static UI or API-only mode, and wires `spotdl/utils/web.py`’s `router` (from `spotdl/api/app.py`’s `create_router()`).

## Layers

### Console CLI

- **Purpose:** Parse argv, load optional `.env` (SPOTIFY_* keys only from CWD), bootstrap config/logging, validate FFmpeg and providers, initialize `SpotifyClient`, then dispatch operations.
- **Location:** `spotdl/console/entry_point.py`, `spotdl/console/download.py`, `spotdl/console/save.py`, `spotdl/console/sync.py`, `spotdl/console/meta.py`, `spotdl/console/url.py`, `spotdl/console/web.py`
- **Contains:** `console_entry_point`, `entry_point`, `OPERATIONS` map (`download`, `sync`, `save`, `meta`, `url`), special handling for frozen executables and `web` operation.
- **Depends on:** `spotdl/utils/arguments.py` (`parse_arguments`), `spotdl/utils/config.py` (`create_settings`), `spotdl/utils/spotify.py`, `spotdl/download/downloader.py`, console submodules.
- **Used by:** `spotdl/__main__.py` and `project.scripts` entry `spotdl = "spotdl:console_entry_point"` in `pyproject.toml`.

### Argument and settings resolution

- **Purpose:** Build argparse groups (operations, Spotify, downloader, web); expose provider choices from `AUDIO_PROVIDERS` / `LYRICS_PROVIDERS` in `spotdl/download/downloader.py`.
- **Location:** `spotdl/utils/arguments.py`, `spotdl/utils/config.py`
- **Contains:** `parse_arguments`, `OPERATIONS` list, merging CLI with config defaults via `create_settings`.

### Download pipeline

- **Purpose:** Turn lists of `Song` into files: concurrency control, per-song search/download, FFmpeg conversion, metadata, optional lyrics/LRC, M3U, archive, error persistence.
- **Location:** `spotdl/download/downloader.py`, `spotdl/download/progress_handler.py`
- **Contains:** `Downloader` (`download_song`, `download_multiple_songs`, `pool_download`, `search`, `search_lyrics`, `search_and_download`), `AUDIO_PROVIDERS` / `LYRICS_PROVIDERS` registries, semaphore-limited `asyncio` + `run_in_executor` for blocking work.
- **Depends on:** `spotdl/providers/audio/*`, `spotdl/providers/lyrics/*`, `spotdl/types/song.py`, `spotdl/types/options.py`, `spotdl/utils/search.py`, `spotdl/utils/ffmpeg.py`, `spotdl/utils/metadata.py`, `spotdl/utils/formatter.py`, `spotdl/utils/m3u.py`, `spotdl/utils/archive.py`, yt-dlp post-processors (SponsorBlock, chapters).
- **Used by:** CLI operations in `spotdl/console/*.py`, `Spotdl` in `spotdl/__init__.py`, API routes in `spotdl/api/routes/download.py` (per-client `Downloader` from `spotdl/api/ws.py` `Client`).

### Providers (audio / lyrics)

- **Purpose:** Resolve a playable/streamable URL or text lyrics from a `Song` (title, artists, Spotify URL, etc.).
- **Location:** `spotdl/providers/audio/` (`base.py`, `youtube.py`, `ytmusic.py`, `soundcloud.py`, `bandcamp.py`, `piped.py`, …), `spotdl/providers/lyrics/` (`base.py`, `genius.py`, `musixmatch.py`, `azlyrics.py`, `synced.py`)
- **Contains:** Classes registered in `AUDIO_PROVIDERS` and `LYRICS_PROVIDERS` in `spotdl/download/downloader.py`; `Downloader` instantiates ordered lists from settings for fallback search.
- **Depends on:** External libraries (yt-dlp, ytmusicapi, requests, etc.) and `spotdl/types/song.py`.
- **Used by:** `Downloader.search`, `Downloader.search_lyrics`, and code paths inside `search_and_download` in `spotdl/download/downloader.py`.

### Types / models

- **Purpose:** TypedDict options for Spotify, downloader, and web; domain models for tracks, playlists, albums, artists, saved queries.
- **Location:** `spotdl/types/options.py`, `spotdl/types/song.py`, `spotdl/types/playlist.py`, `spotdl/types/album.py`, `spotdl/types/artist.py`, `spotdl/types/saved.py`, `spotdl/types/result.py`, `spotdl/types/__init__.py`
- **Contains:** `DownloaderOptions`, `WebOptions`, `SpotifyOptions`, `Song` (including `json` serialization used by WebSocket updates).
- **Depends on:** Mostly stdlib typing; consumed across utils, download, API.

### Utils (cross-cutting)

- **Purpose:** Spotify client singleton, query parsing and song gathering, formatting output paths, FFmpeg helpers, logging, GitHub UI fetch, web static helpers, matching, config defaults.
- **Location:** `spotdl/utils/` — notably `spotdl/utils/search.py`, `spotdl/utils/spotify.py`, `spotdl/utils/formatter.py`, `spotdl/utils/ffmpeg.py`, `spotdl/utils/metadata.py`, `spotdl/utils/config.py`, `spotdl/utils/web.py`, `spotdl/utils/logging.py`
- **Contains:** `get_simple_songs` / `parse_query` (query → `List[Song]`), `reinit_song`, `gather_known_songs`, `create_file_name`, `embed_metadata`, `convert`.
- **Used by:** Console, `Downloader`, and API layers.

### FastAPI app (routes, WebSocket, state)

- **Purpose:** HTTP API for songs, downloads, settings, system, log streaming; WebSocket for per-client progress; global process state for Uvicorn lifecycle.
- **Location:**
  - Router assembly: `spotdl/api/app.py` (`create_router`)
  - State: `spotdl/api/state.py` (`ApplicationState`, module singleton `app_state`)
  - WebSocket + client binding: `spotdl/api/ws.py` (`Client`, `websocket_endpoint`, `get_client`)
  - Routes: `spotdl/api/routes/songs.py`, `spotdl/api/routes/download.py`, `spotdl/api/routes/settings.py`, `spotdl/api/routes/system.py`, `spotdl/api/log_stream.py`
  - Public re-exports: `spotdl/api/__init__.py`
- **Contains:** `FastAPI` instance created in `spotdl/console/web.py` (not in `app.py`); `spotdl/utils/web.py` sets `router = create_router()` and is included on the app. `Depends(get_current_state)` injects shared state. Each `Client` clones `DownloaderOptions` and owns a `Downloader` sharing `app_state.loop`.
- **Depends on:** `Downloader`, `ProgressHandler`, `Song`, config defaults, log queue handlers.
- **Used by:** Browser or `apps/web` frontend (see repo `apps/web/`), or API-only mode with external origin on port 3000 (CORS in `spotdl/console/web.py`).

## Data Flow: Query → File

1. **Input:** User passes `operation` and `query` (CLI) or API calls with URLs / search (web).
2. **Resolution to `Song`:** `spotdl/console/download.py` calls `get_simple_songs` in `spotdl/utils/search.py` (CLI download). Library code uses `parse_query` from the same module via `Spotdl.search` in `spotdl/__init__.py`. Spotify + optional YTM data populate `Song` instances.
3. **Batch download:** `Downloader.download_multiple_songs` in `spotdl/download/downloader.py` optionally expands albums (`songs_from_albums`), filters by archive, sets progress counts, builds async tasks `pool_download(song)` per track.
4. **Per track:** `pool_download` acquires semaphore, runs `search_and_download` in a thread pool executor (Windows: `ProactorEventLoop`). Inside `search_and_download`: validate/rehydrate metadata (`reinit_song`), compute output path (`create_file_name` in `spotdl/utils/formatter.py`), optional skip/overwrite branches, `search_lyrics`, then `search` across audio providers until a URL is found.
5. **Fetch and transcode:** Download via provider/yt-dlp pipeline to temp, optional SponsorBlock/chapters, `convert` / FFmpeg in `spotdl/utils/ffmpeg.py`, move to final path under `output` template.
6. **Post-process:** `embed_metadata` in `spotdl/utils/metadata.py`, optional LRC (`spotdl/utils/lrc.py`), `.m3u` generation (`spotdl/utils/m3u.py`), archive updates (`spotdl/utils/archive.py`), optional `.spotdl` JSON export (`save_file` setting).

**Web variant:** HTTP handlers in `spotdl/api/routes/download.py` resolve output under `web_output_dir`, attach `ProgressHandler` with `client.song_update` callback so `spotdl/api/ws.py` `Client.send_update` pushes JSON to the WebSocket from worker threads via `asyncio.run_coroutine_threadsafe` on `app_state.loop`.

```mermaid
flowchart LR
  subgraph cli[Console / API]
    EP[entry_point / routes]
  end
  subgraph resolve[Query resolution]
    SR[utils/search.py]
  end
  subgraph core[Download pipeline]
    DL[download/downloader.py]
    PH[download/progress_handler.py]
  end
  subgraph prov[Providers]
    AP[providers/audio]
    LP[providers/lyrics]
  end
  subgraph io[Output]
    FF[utils/ffmpeg.py]
    MD[utils/metadata.py]
    FS[(Audio files)]
  end
  EP --> SR
  SR --> DL
  DL --> AP
  DL --> LP
  DL --> FF
  DL --> MD
  MD --> FS
```

## Entry Points

| Entry | Location | Role |
|-------|----------|------|
| CLI script | `pyproject.toml` → `spotdl:console_entry_point` | Delegates to `spotdl/console/entry_point.py` |
| `python -m spotdl` | `spotdl/__main__.py` | Calls `console_entry_point()` |
| Web server | `spotdl/console/web.py` → `web()` | Builds `FastAPI`, mounts static SPA or API-only, runs `uvicorn.Server` |
| API router | `spotdl/api/app.py` → `create_router()` | Included from `spotdl/utils/web.py` as `router` |
| Library | `spotdl/__init__.py` → `Spotdl` | Initializes `SpotifyClient` + `Downloader`, exposes `search` / `download` / `download_songs` |

## Error Handling

- **Strategy:** Domain exceptions (`DownloaderError`, `FFmpegError`, `SpotifyError`) raised from entry point validation; generic exceptions optionally appended to `save_errors` file from `spotdl/console/entry_point.py`. `Downloader` collects string errors in `self.errors` and optional file logging from `download_multiple_songs`.
- **API:** Routes map Spotify errors to HTTP exceptions (see `spotdl/api/routes/songs.py` docstrings). Failed downloads may attach `_spotdl_last_failure_detail` on `Song` objects (constant `SPOTDL_LAST_FAILURE_ATTR` in `spotdl/download/downloader.py`, mirrored in `spotdl/api/routes/download.py`).

## Cross-Cutting Concerns

- **Logging:** `spotdl/utils/logging.py` (`init_logging`); web download path adds `QueueLogHandler` via `spotdl/api/log_stream.py`.
- **Validation:** CLI via argparse in `spotdl/utils/arguments.py`; runtime checks in `spotdl/console/entry_point.py` (FFmpeg, YTM connectivity, save file extension).
- **Authentication:** Spotify OAuth / client credentials via `spotdl/utils/spotify.py` and CLI flags defined in `spotdl/utils/arguments.py` (`parse_spotify_options`). `.env` loading for `SPOTIFY_*` is CLI-only in `spotdl/console/entry_point.py` (`_load_dotenv_cwd`).

---

*Architecture analysis: 2026-04-13*
