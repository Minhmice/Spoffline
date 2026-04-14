# Codebase Concerns

**Analysis Date:** 2026-04-13

## Third-party terms of service (Spotify / YouTube)

- **Spotify Web API (metadata only):** `spotdl/utils/spotify.py` documents that a Spotify API key and secret are required; OAuth user scopes include `user-library-read`, `user-follow-read`, `playlist-read-private` when `user_auth` is enabled. Use of the API remains subject to [Spotify Developer Terms](https://developer.spotify.com/terms); this project does not embed legal advice.
- **Audio sources (YouTube / YouTube Music / Piped / SoundCloud):** Matching and download paths use `yt-dlp`, `pytube`, `ytmusicapi`, etc. (`pyproject.toml`). That is separate from Spotify’s streaming product and is governed by each provider’s terms; operators assume compliance risk.
- **Mitigation (operational):** `README.md` describes the flow (Spotify link → YouTube/Piped audio); teams should document acceptable use internally. No automated ToS checks in code.

## Rate limits and throttling

- **Spotify:** `SpotifyClient.init` in `spotdl/utils/spotify.py` passes `status_forcelist=(429, 500, 502, 503, 504, 404)` into Spotipy’s client (retries on those HTTP statuses). GETs also retry on timeout/connection errors up to `max_retries`.
- **API surface:** `spotdl/api/routes/songs.py` maps Spotify `429` to a clear HTTP error: *"Spotify rate limit (429). Thử lại sau."* — mitigation is backoff / fewer concurrent calls / own Spotify app credentials (`README.md` notes credentials to reduce limit issues).
- **GitHub (version checks):** `spotdl/api/routes/system.py` catches `RateLimitError` from `spotdl/utils/github.py` (exact behavior: see that module).

## Authentication and credentials handling

- **Spotify client credentials vs user OAuth:** `spotdl/utils/spotify.py` — `SpotifyClientCredentials` when `user_auth` is false; `SpotifyOAuth` with `redirect_uri="http://127.0.0.1:9900/"` when `user_auth` is true. Tokens/cache are managed by Spotipy `CacheFileHandler` or `MemoryCacheHandler` under paths from `spotdl/utils/config.py` (`get_cache_path()` → `~/.spotdl/.spotipy` or XDG `~/.config/spotdl/.spotipy` on Linux; `get_spotify_cache_path()` for optional JSON cache file).
- **Disk exposure:** Cached OAuth and client-credential flows can write secrets/tokens under the user’s spotdl config directory — treat that directory like credential storage (permissions, backups, shared machines).
- **Web API:** Endpoints do not implement application-level auth; see **Local web API** below. `spotdl/api/routes/settings.py` lists sensitive CLI keys (`client_id`, `client_secret`, `auth_token`) as settings keys — ensure config files are not served or committed.

## Frozen executable and FFmpeg bootstrap

- **Frozen builds:** `spotdl/console/entry_point.py` — if `is_executable()` (frozen), missing FFmpeg triggers `download_ffmpeg()` before the same FFmpeg check as non-frozen runs.
- **Binary provenance:** `spotdl/utils/ffmpeg.py` — `download_ffmpeg()` fetches a platform-specific binary from fixed GitHub release URLs (`FFMPEG_URLS`, eugeneware/ffmpeg-static). **Risk:** supply chain and trust in that host; **mitigation:** use system `ffmpeg` (`shutil.which`) or `spotdl --ffmpeg /path/to/ffmpeg` / config, and verify checksums out-of-band if policy requires.
- **Runtime path:** `spotdl/download/downloader.py` falls back to `get_ffmpeg_path()` when default `"ffmpeg"` is not on `PATH`.

## Provider fragility (search / download)

- **YouTube Music blocking:** `spotdl/utils/downloader.py` `check_ytmusic_connection()` — empty YTM search results ⇒ blocked. `spotdl/console/entry_point.py` raises `DownloaderError` with explicit mitigation: *VPN, switch `youtube-music` to `piped`, or other audio providers*.
- **Web stack default:** `spotdl/console/web.py` comment — if providers include YouTube Music but not `youtube`, **`youtube` is appended** so another source can be tried when a video is unavailable.
- **General:** Downloader provider map in `spotdl/download/downloader.py`; `yt-dlp` upper bound in `pyproject.toml` — upstream extractor changes frequently; expect periodic breakage until dependency bump.

## Local web API security

- **No session/login on HTTP API:** `spotdl/api/ws.py` — `get_client` accepts any `client_id` query parameter and **`Client.get_or_create_headless`** registers clients without a prior WebSocket proof — any caller who can reach the server can pass a `client_id` and invoke download/file routes.
- **CORS:** `spotdl/console/web.py` merges `spotdl/utils/web.py` `ALLOWED_ORIGINS` with `web_settings["allowed_origins"]` and sets `allow_origin_regex` for `localhost` / `127.0.0.1` with any port; `allow_credentials=True`. Broader `--allowed-origins` increases cross-origin trust — restrict in untrusted networks.
- **Binding:** Default `host` in `spotdl/utils/config.py` `WEB_OPTIONS` is `"localhost"`; if operators set `0.0.0.0`, the service may be reachable on the LAN (`spotdl/console/web.py` opens browser with `127.0.0.1` when host is `0.0.0.0`). **Mitigation:** firewall, reverse proxy with auth, or bind to loopback only.
- **Path traversal (partially mitigated):** `spotdl/api/routes/download.py` — `download_file` and `download_zip` resolve paths and require `Path.relative_to(expected_base)` under `web_output_dir`; wrong base ⇒ 400. Still depends on correct `web_output_dir` and no hostile symlink edge cases on the host FS.
- **Operational logging:** Same file writes optional debug lines under `.cursor/debug.log` on failed downloads (`#region agent log`) — avoid shipping that in production builds if log paths or PII are sensitive.

## Dependency pins and drift

- **`pyproject.toml`:** Production deps use semver ranges (e.g. `yt-dlp>=2025.09.26,<2027`, `fastapi>=0.103.0,<0.104`, `websockets~=14.1`). **Risk:** reproducible installs need `uv.lock` / pinned env; upper bounds can hide security patches until range widened.
- **`uv.lock`:** Prefer locked installs for CI and releases; bump `yt-dlp` deliberately when extractors break.

## Tech debt / hygiene (related)

- **Spotify 404 in retry list:** `spotdl/utils/spotify.py` includes `404` in `status_forcelist` — may mask permanent “not found” with retries (behavior worth reviewing if Spotify calls feel slow or noisy).

---

*Concerns audit: 2026-04-13*
