# spotdl — full repository guide

This document describes how this repository is organized, how the pieces fit together, and how to develop and test it. It was written from a codebase scan (see [`.planning/codebase/`](.planning/codebase/)) and from `pyproject.toml`, not by paraphrasing the short root README.

**Package:** `spotdl` (version in [`pyproject.toml`](pyproject.toml))  
**Python:** `>=3.10,<3.14`  
**License:** MIT ([`LICENSE`](LICENSE))

---

## Table of contents

1. [What this project does](#what-this-project-does)
2. [Top-level layout](#top-level-layout)
3. [Package `spotdl/` in detail](#package-spotdl-in-detail)
4. [Data flow: from query to audio file](#data-flow-from-query-to-audio-file)
5. [Web stack: FastAPI + Next.js](#web-stack-fastapi--nextjs)
6. [Configuration](#configuration)
7. [Root utilities](#root-utilities)
8. [Development](#development)
9. [Testing](#testing)
10. [Risks and operational concerns](#risks-and-operational-concerns)
11. [Where to add features](#where-to-add-features)

---

## What this project does

- Reads **metadata** from Spotify (playlists, albums, tracks, artists, saved library when authenticated).
- Finds **audio** through pluggable providers (YouTube Music, YouTube, Piped, SoundCloud, Bandcamp, etc.).
- **Downloads**, optionally transcodes with **FFmpeg**, and **writes tags** (mutagen) plus optional lyrics (several lyrics backends).
- Exposes a **CLI** (`spotdl` script) and an optional **local web API** (FastAPI + WebSocket) used by the `apps/web/` Next.js frontend.

---

## Top-level layout

| Path | Role |
|------|------|
| [`spotdl/`](spotdl/) | All runtime Python code: CLI, download engine, providers, types, utils, API. |
| [`tests/`](tests/) | `pytest` suites mirroring package areas; VCR cassettes under `tests/**/cassettes/`. |
| [`apps/web/`](apps/web/) | Next.js 15 + React 19 UI; dev scripts run the Python API and Next together. |
| [`scripts/`](scripts/) | Optional maintenance scripts (not part of the default wheel unless documented). |
| [`.planning/codebase/`](.planning/codebase/) | Generated architecture/stack/testing/concerns notes from codebase mapping. |
| [`pyproject.toml`](pyproject.toml) | Dependencies, `[project.scripts]` → `spotdl`, dev tooling, pytest options. |
| [`uv.lock`](uv.lock) | Locked dependency graph for `uv`. |
| [`get_spotify_credentials.py`](get_spotify_credentials.py) | Helper for Spotify app credentials. |
| [`config.json.example`](config.json.example) | Example `client_id` / `client_secret` shape for local config. |

---

## Package `spotdl/` in detail

### Console (`spotdl/console/`)

- [`entry_point.py`](spotdl/console/entry_point.py) — main CLI bootstrap: optional `.env` (`SPOTIFY_*` from cwd), config generation, FFmpeg and provider checks, `SpotifyClient`, dispatch to `OPERATIONS` (`download`, `sync`, `save`, `meta`, `url`) or `web`.
- One module per operation: [`download.py`](spotdl/console/download.py), [`sync.py`](spotdl/console/sync.py), [`save.py`](spotdl/console/save.py), [`meta.py`](spotdl/console/meta.py), [`url.py`](spotdl/console/url.py), [`web.py`](spotdl/console/web.py).

### Download engine (`spotdl/download/`)

- [`downloader.py`](spotdl/download/downloader.py) — `Downloader`: async coordination, provider registries (`AUDIO_PROVIDERS`, `LYRICS_PROVIDERS`), search, per-track download, errors collection.
- [`progress_handler.py`](spotdl/download/progress_handler.py) — progress reporting for Rich TUI and for web clients.

### Providers

- **Audio** — [`spotdl/providers/audio/`](spotdl/providers/audio/): `youtube`, `ytmusic`, `piped`, `soundcloud`, `bandcamp`, `sliderkz`, shared logic in [`base.py`](spotdl/providers/audio/base.py) (yt-dlp integration, etc.).
- **Lyrics** — [`spotdl/providers/lyrics/`](spotdl/providers/lyrics/): `genius`, `musixmatch`, `azlyrics`, `synced` (via `syncedlyrics`), plus [`base.py`](spotdl/providers/lyrics/base.py).

### Types (`spotdl/types/`)

Domain models and settings shapes: `song`, `playlist`, `album`, `artist`, `saved`, `result`, and [`options.py`](spotdl/types/options.py) (`DownloaderOptions`, `SpotifyOptions`, `WebOptions`, …).

### Utils (`spotdl/utils/`)

Cross-cutting: [`arguments.py`](spotdl/utils/arguments.py) (argparse), [`config.py`](spotdl/utils/config.py) (defaults, `create_settings`), [`spotify.py`](spotdl/utils/spotify.py), [`search.py`](spotdl/utils/search.py) (queries → songs), [`formatter.py`](spotdl/utils/formatter.py), [`ffmpeg.py`](spotdl/utils/ffmpeg.py), [`metadata.py`](spotdl/utils/metadata.py), [`m3u.py`](spotdl/utils/m3u.py), [`archive.py`](spotdl/utils/archive.py), [`logging.py`](spotdl/utils/logging.py), [`web.py`](spotdl/utils/web.py) (mounts API router), matching, GitHub helpers, etc.

### API (`spotdl/api/`)

- [`app.py`](spotdl/api/app.py) — `create_router()`: REST routers + WebSocket.
- [`state.py`](spotdl/api/state.py) — process-wide `ApplicationState`.
- [`ws.py`](spotdl/api/ws.py) — WebSocket clients and per-client `Downloader`.
- [`routes/`](spotdl/api/routes/) — `songs`, `download`, `settings`, `system`; [`log_stream.py`](spotdl/api/log_stream.py) for SSE-style log streaming.

### Library entry

- [`__init__.py`](spotdl/__init__.py) — public `Spotdl` class and exports.
- [`__main__.py`](spotdl/__main__.py) — `python -m spotdl` → `console_entry_point()`.

---

## Data flow: from query to audio file

1. **Input:** CLI `query` / operation args, or HTTP API + WebSocket client in web mode.
2. **Resolve to `Song`:** [`spotdl/utils/search.py`](spotdl/utils/search.py) (`get_simple_songs`, `parse_query`) uses Spotify (and provider-specific search) to build `Song` instances.
3. **Batch:** `Downloader.download_multiple_songs` schedules work with concurrency limits.
4. **Per track:** `search_and_download` — rehydrate metadata, pick output path (`create_file_name`), optional lyrics search, try audio providers in order until a source works.
5. **Fetch / process:** yt-dlp / provider-specific download → optional SponsorBlock or chapter post-processors → FFmpeg `convert` where needed.
6. **Finish:** embed metadata, optional LRC, M3U / archive / `.spotdl` save file per settings.

In **web** mode, progress is pushed over the WebSocket using callbacks wired in [`spotdl/api/ws.py`](spotdl/api/ws.py) and routes in [`spotdl/api/routes/download.py`](spotdl/api/routes/download.py).

```mermaid
flowchart LR
  subgraph input [Input]
    CLI[CLI_or_API]
  end
  subgraph resolve [Resolution]
    SR[utils/search.py]
  end
  subgraph core [Download]
    DL[download/downloader.py]
  end
  subgraph prov [Providers]
    AP[providers/audio]
    LP[providers/lyrics]
  end
  subgraph out [Output]
    FF[utils/ffmpeg.py]
    MD[utils/metadata.py]
    FS[Files]
  end
  CLI --> SR
  SR --> DL
  DL --> AP
  DL --> LP
  DL --> FF
  DL --> MD
  MD --> FS
```

---

## Web stack: FastAPI + Next.js

- **Python:** [`spotdl/console/web.py`](spotdl/console/web.py) builds a `FastAPI` app, configures CORS and static hosting (unless `--api-only`), runs **Uvicorn**.
- **Router:** [`spotdl/utils/web.py`](spotdl/utils/web.py) exposes `router` from [`spotdl/api/app.py`](spotdl/api/app.py) `create_router()`.
- **Frontend:** [`apps/web/package.json`](apps/web/package.json) — `npm run dev` (from repo root) proxies to the web workspace and uses `concurrently` to run [`apps/web/scripts/start-backend.js`](apps/web/scripts/start-backend.js) (expects a local `.venv` / `spotdl` on the developer machine) and `next dev --turbopack`.

For day-to-day UI development, read `apps/web/README.md` if present; API contract lives in `spotdl/api/routes/` and `spotdl/api/ws.py`.

---

## Configuration

- **Spotify:** `config.json` in user/config paths (see [`spotdl/utils/config.py`](spotdl/utils/config.py)) or environment variables; optional `.env` in **current working directory** for `SPOTIFY_*` only (CLI).
- **Example keys:** [`config.json.example`](config.json.example) — replace placeholder values with your app credentials.
- **Downloader / web:** numerous CLI flags in [`spotdl/utils/arguments.py`](spotdl/utils/arguments.py); defaults merged in `create_settings`.

---

## Root utilities

| File | Purpose |
|------|---------|
| [`get_spotify_credentials.py`](get_spotify_credentials.py) | Assist with obtaining Spotify API credentials. |
| [`scripts/rename_mp3_from_tags.py`](scripts/rename_mp3_from_tags.py) | Example / maintenance script for renaming files from tags. |

---

## Development

- **Install:** `uv sync` from repo root (see dev dependency group in `pyproject.toml`).
- **Style:** Black, isort (`profile = "black"`), Pylint (`fail-under = 9` in `pyproject.toml`), `.editorconfig` for indentation.
- **Typing:** `mypy` is listed as a dev dependency; there is no `[tool.mypy]` block in `pyproject.toml` — run with explicit paths or add config as the project evolves.

Details: [`.planning/codebase/CONVENTIONS.md`](.planning/codebase/CONVENTIONS.md).

---

## Testing

```bash
uv sync
pytest
pytest --cov=spotdl
```

- **Framework:** pytest with `asyncio_mode = auto`; marker `vcr` registered in `pyproject.toml`.
- **VCR:** HTTP-heavy tests use `@pytest.mark.vcr()` and YAML cassettes under `tests/**/cassettes/`. Use `pytest --disable-vcr` for live network validation when appropriate.
- **Prerequisites:** FFmpeg on PATH for many tests (see [`tests/README.md`](tests/README.md)).

Details: [`.planning/codebase/TESTING.md`](.planning/codebase/TESTING.md).

---

## Risks and operational concerns

Summary (expanded in [`.planning/codebase/CONCERNS.md`](.planning/codebase/CONCERNS.md)):

- **Legal / ToS:** Spotify API is for metadata; matched audio comes from other services — compliance is your responsibility.
- **Blocking:** YouTube Music may block automated access; CLI suggests VPN, `piped`, or other audio providers.
- **Local API:** Default binding is `localhost`; exposing the server broadly has security implications (CORS, no app-level auth on the API). Treat downloads and settings as sensitive on shared networks.
- **Credentials:** OAuth and cache files on disk — protect the spotdl config directory.
- **FFmpeg static download:** Optional bootstrap from third-party binaries — verify trust policies before relying on it in production.

---

## Where to add features

| Goal | Where |
|------|--------|
| New CLI flag / default | [`spotdl/utils/arguments.py`](spotdl/utils/arguments.py), [`spotdl/utils/config.py`](spotdl/utils/config.py) |
| New subcommand | New module under `spotdl/console/`, register in [`entry_point.py`](spotdl/console/entry_point.py) `OPERATIONS` and arguments |
| New audio / lyrics provider | `spotdl/providers/...`, export, register in `AUDIO_PROVIDERS` / `LYRICS_PROVIDERS` in [`downloader.py`](spotdl/download/downloader.py) |
| New HTTP route | `spotdl/api/routes/<name>.py`, include in [`app.py`](spotdl/api/app.py) |
| New field on `Song` / options | [`spotdl/types/`](spotdl/types/) + any WebSocket JSON usage |
| Tests | Mirror layout under [`tests/`](tests/) |

---

## Integration reference

External systems (Spotify, yt-dlp, YouTube Music, SoundCloud, lyrics sources, FFmpeg) are cataloged in [`.planning/codebase/INTEGRATIONS.md`](.planning/codebase/INTEGRATIONS.md).

---

*Generated as part of a repo documentation pass; for the short quickstart see [`README.md`](README.md).*
