# Codebase Structure

**Analysis Date:** 2026-04-13

## Directory Layout (summary)

```
spotify-downloader/
├── spotdl/                 # Main Python package (CLI, download, API, providers, types, utils)
├── tests/                  # pytest suites (unit, providers, console, cassettes)
├── apps/web/                # Next.js frontend (dev against API-only backend)
├── scripts/                # Ad-hoc maintenance scripts (e.g. rename_mp3_from_tags.py)
├── .planning/              # Planning / codebase intel (this folder)
├── pyproject.toml          # Project metadata, dependencies, spotdl console script
├── uv.lock                 # uv lockfile (when using uv)
├── get_spotify_credentials.py   # Helper script at repo root
├── config.json.example     # Example downloader/config shape (if present)
└── README.md, LICENSE, …   # Project docs and legal
```

## Top-Level Responsibilities

**`spotdl/`**

- All runtime logic: console commands, `Downloader`, FastAPI router pieces, Spotify integration, search/query parsing, FFmpeg and metadata helpers, audio/lyrics provider implementations, typed options and domain models.

**`tests/`**

- Mirrors package areas: `tests/utils/`, `tests/types/`, `tests/providers/`, `tests/console/`, HTTP cassettes for external calls, `conftest.py` for pytest fixtures.

**`apps/web/`**

- Separate Node/Next.js UI; `apps/web/scripts/start-backend.js` coordinates local dev with Python API. Not imported by the `spotdl` package at runtime.

**`scripts/`**

- Optional one-off tools; not part of the installed `spotdl` distribution unless documented separately.

**`.planning/`**

- Internal planning artifacts (e.g. `.planning/codebase/*.md`); safe place for architecture notes consumed by planning workflows.

**Root config**

- `pyproject.toml`: dependencies (FastAPI, uvicorn, spotipy, yt-dlp, …), `spotdl` entrypoint, dev tools (pytest, black, pylint, mypy).
- `.pylintrc`, `.editorconfig`: style and lint configuration.

## Key Subpackages under `spotdl/`

| Path | Responsibility |
|------|----------------|
| `spotdl/console/` | CLI entry (`entry_point.py`), per-operation modules (`download.py`, `web.py`, `sync.py`, `save.py`, `meta.py`, `url.py`). |
| `spotdl/download/` | `Downloader` orchestration, `ProgressHandler` / TUI or web progress callbacks. |
| `spotdl/providers/audio/` | YouTube, YouTube Music, SoundCloud, Bandcamp, Piped, etc.; base class in `base.py`. |
| `spotdl/providers/lyrics/` | Genius, Musixmatch, AZLyrics, Synced lyrics; base in `base.py`. |
| `spotdl/types/` | `Song`, playlist/album/artist models, `options.py` TypedDicts for Spotify/downloader/web. |
| `spotdl/utils/` | Arguments, config, Spotify client, search/query, formatter, ffmpeg, metadata, m3u, archive, logging, web helpers (`web.py`), matching, GitHub UI download. |
| `spotdl/api/` | `create_router` (`app.py`), global `app_state` (`state.py`), WebSocket client model (`ws.py`), REST routes (`routes/`), log streaming (`log_stream.py`). |

## Key File Locations

**Entry points**

- `spotdl/__main__.py` — module execution entry.
- `spotdl/__init__.py` — exports `Spotdl`, `console_entry_point`, `__version__`.
- `spotdl/console/entry_point.py` — primary CLI bootstrap and operation dispatch.

**Configuration and CLI definition**

- `spotdl/utils/arguments.py` — argparse tree and operation list.
- `spotdl/utils/config.py` — defaults, `create_settings`, paths for config and web UI cache.

**Core download path**

- `spotdl/download/downloader.py` — provider registries and download pipeline.
- `spotdl/utils/search.py` — queries → `Song` lists and related helpers.

**Web stack assembly**

- `spotdl/console/web.py` — `FastAPI` + Uvicorn + static mount.
- `spotdl/utils/web.py` — `router = create_router()`, CORS-related constants, SPA static file helper.
- `spotdl/api/app.py` — composes routers and WebSocket route.

## Naming Conventions

**Files:** Lowercase with underscores (`entry_point.py`, `downloader.py`). Route modules named by resource (`songs.py`, `download.py`).

**Directories:** Plural for provider categories (`providers/audio`, `providers/lyrics`); singular role names (`console`, `download`, `api`, `utils`, `types`).

## Where to Add New Code

**New CLI flag or operation**

- Flags: extend `spotdl/utils/arguments.py` and defaults in `spotdl/utils/config.py`.
- New operation: add handler under `spotdl/console/`, register in `OPERATIONS` in `spotdl/console/entry_point.py` and in `OPERATIONS` / choices in `spotdl/utils/arguments.py`.

**New audio or lyrics provider**

- Implement class under `spotdl/providers/audio/` or `spotdl/providers/lyrics/`, export from `__init__.py`, register dict in `spotdl/download/downloader.py` (`AUDIO_PROVIDERS` / `LYRICS_PROVIDERS`), add argparse choices via same dicts.

**New REST or WS behavior**

- New routes: `spotdl/api/routes/<name>.py` with `APIRouter`, export and `include_router` in `spotdl/api/app.py`.
- Shared state: extend `ApplicationState` in `spotdl/api/state.py` with care for thread/async boundaries.

**New domain field on songs or settings**

- Types: `spotdl/types/song.py` / `spotdl/types/options.py`; serialization: `Song.json` usage in `spotdl/api/ws.py` and any Pydantic models in routes.

**Tests**

- Place under `tests/` mirroring the area (`tests/providers/audio/`, `tests/utils/`, etc.); use existing cassette patterns for HTTP-heavy code.

---

*Structure analysis: 2026-04-13*
