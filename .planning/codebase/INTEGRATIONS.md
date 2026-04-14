# External Integrations

**Analysis Date:** 2026-04-13

## APIs & External Services

**Spotify (metadata, playlists, tracks):**

- **Client library:** `spotipy` (declared in `pyproject.toml`).
- **Implementation:** `spotdl/utils/spotify.py` — `SpotifyClientCredentials`, `SpotifyOAuth`, `Spotify` from `spotipy`; optional HTTP via `requests` for related flows.
- **Auth:** Application credentials and optional user OAuth as described in `README.md` — use `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` (or `config.json` keys); never commit real values.

**YouTube (search + legacy stream path):**

- **Client library:** `pytube` (`pyproject.toml`).
- **Implementation:** `spotdl/providers/audio/youtube.py` — `pytube.Search`, `pytube.YouTube`, `innertube` client version pinning.

**YouTube Music (search, ISRC-aware results):**

- **Client library:** `ytmusicapi` (`pyproject.toml`).
- **Implementation:** `spotdl/providers/audio/ytmusic.py` — `YTMusic(language="de")` for queries.

**Generic / Piped / metadata extraction (yt-dlp):**

- **Library:** `yt-dlp` (`pyproject.toml`).
- **Implementation:**
  - `spotdl/providers/audio/base.py` — `YoutubeDL` for download metadata and audio handling baseline.
  - `spotdl/providers/audio/piped.py` — `YoutubeDL` for Piped instances.
  - `spotdl/download/downloader.py` — `ModifyChaptersPP`, `SponsorBlockPP` from `yt_dlp.postprocessor.*`; progress hooks and error messages reference yt-dlp.
  - `spotdl/utils/formatter.py` — `yt_dlp.parse_options`, `sanitize_filename`.
  - CLI passthrough: `--yt-dlp-args` in `spotdl/utils/arguments.py`, `yt_dlp_args` in `spotdl/utils/config.py` / `spotdl/types/options.py`.

**SoundCloud:**

- **Client library:** `soundcloud-v2` (imported as `soundcloud` in code; `pyproject.toml` lists `soundcloud-v2`).
- **Implementation:** `spotdl/providers/audio/soundcloud.py` — `SoundCloud` client and `Track` resources.

**Lyrics (HTTP / third-party lyric sites and synced providers):**

- **Packaged provider:** `syncedlyrics` — `spotdl/providers/lyrics/synced.py` (docstring notes sources such as Deezer, NetEase surfaced via that library).
- **In-repo HTTP/scraping-style providers:** `spotdl/providers/lyrics/genius.py`, `musixmatch.py`, `azlyrics.py`; base type `spotdl/providers/lyrics/base.py`; registry exports `spotdl/providers/lyrics/__init__.py`.
- **Wiring:** `spotdl/download/downloader.py` maps `LYRICS_PROVIDERS` (`genius`, `musixmatch`, `azlyrics`, `synced`).

**Other audio source (not in your headline list but registered):**

- **Bandcamp** — `spotdl/providers/audio/bandcamp.py`, included in `AUDIO_PROVIDERS` in `spotdl/download/downloader.py`.

## Data Storage

**Databases:**

- Not applicable — no application database; local files and optional Spotify token cache paths via `spotdl/utils/config.py` / `spotdl/utils/spotify.py` (`CacheFileHandler`, etc.).

**File Storage:**

- Local filesystem for downloads, temp dirs, web output; paths controlled by downloader/web options (`spotdl/console/web.py`, `spotdl/utils/config.py`).

**Caching:**

- Spotify OAuth / API cache handlers (`spotdl/utils/spotify.py`); optional on-disk cache paths from config helpers.

## Authentication & Identity

**Spotify Developer app:**

- Client credentials flow for metadata; optional user OAuth (`user_auth`) for restricted playlists — see `README.md` and `spotdl/utils/spotify.py`.

**YouTube / YTMusic / SoundCloud:**

- Mostly unauthenticated public API / scraping patterns in the referenced provider modules; behavior depends on upstream service policies.

## Monitoring & Observability

**Error tracking:**

- None as a dedicated SaaS integration; logging via Python `logging`, uvicorn loggers in `spotdl/console/web.py`.

**Logs:**

- Standard logging; for web API, per-client log queues and **SSE** streaming in `spotdl/api/log_stream.py` (`StreamingResponse`).

## CI/CD & Deployment

**Hosting:**

- Not prescribed in the analyzed files; local `uvicorn` server on configurable host/port from web options (`spotdl/console/web.py`).

**CI Pipeline:**

- Not analyzed in this document; check `.github/` or other CI configs if present outside the requested reads.

## Environment Configuration

**Required env vars (conceptual):**

- Spotify: `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` (and optional web output vars such as `SPOTDL_WEB_OUTPUT_DIR` per `README.md`).

**Secrets location:**

- `.env` or `config.json` at project / user config paths per `README.md` — do not commit.

## Webhooks & Callbacks

**Incoming:**

- **FastAPI HTTP routes** under `spotdl/api/routes/` (songs, download, settings, system) and **WebSocket** `/api/ws` registered in `spotdl/api/app.py` → `spotdl/api/ws.py`.
- **SSE** log stream routes in `spotdl/api/log_stream.py`.

**Outgoing:**

- Outbound HTTP to Spotify, YouTube/YT Music, lyrics sites, SoundCloud, optional GitHub fetch for bundled UI assets (`spotdl/utils/github.py` referenced from `spotdl/console/web.py` for static UI distribution).

## FFmpeg

**Role:**

- Transcoding, duration probing, format conversion — `spotdl/utils/ffmpeg.py` (`subprocess` to `ffmpeg`, bundled static download URLs, `convert`, path resolution).

**Install:**

- System FFmpeg or `spotdl --download-ffmpeg` per `README.md`.

## FastAPI, Uvicorn, WebSockets

**Assembly:**

- `spotdl/api/app.py` — `APIRouter` with routers + `websocket_endpoint`.
- `spotdl/console/web.py` — constructs `FastAPI`, CORS, mounts static SPA when not `api_only`, runs `uvicorn` `Server`/`Config`.

**Real-time:**

- `spotdl/api/ws.py` — `WebSocket` from FastAPI; per-client `Downloader` and progress updates.
- Runtime dependency `websockets~=14.1` in `pyproject.toml` supports the ASGI stack used by Uvicorn/Starlette.

---

*Integration audit: 2026-04-13*
