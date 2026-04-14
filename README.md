# spotdl

[![Python 3.10–3.13](https://img.shields.io/badge/python-3.10–3.13-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/spotdl.svg)](https://pypi.org/project/spotdl/)

Download Spotify playlists and tracks with album art and metadata. Audio is resolved from configured providers (for example YouTube Music or YouTube via **yt-dlp**), not from Spotify’s streaming API.

**Upstream:** [spotDL/spotify-downloader](https://github.com/spotDL/spotify-downloader) · **Docs (project):** [Read the Docs](https://spotdl.rtfd.io/en/latest/)

## Quick install

```bash
# From a clone of this repo (uses uv.lock)
uv sync

# Or editable install with pip
pip install -e .
```

**FFmpeg** is required. Use a system install, or ask spotdl to fetch a static build where supported:

```bash
spotdl --download-ffmpeg
```

## Spotify credentials

Create a [Spotify Developer](https://developer.spotify.com/dashboard) app, then either:

- Copy [`config.json.example`](config.json.example) to `config.json` and fill `client_id` / `client_secret`, or  
- Set `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` (optional: load from a `.env` in the current working directory for `SPOTIFY_*` keys — see [`spotdl/console/entry_point.py`](spotdl/console/entry_point.py)).

## Common commands

```bash
spotdl download <query_or_url>
spotdl web
spotdl --help
```

Operations include `download`, `sync`, `save`, `meta`, `url`, and `web` (local API and optional UI).

## Web UI (optional)

Bundled flow:

```bash
spotdl web
```

Split **API-only** + **Next.js** dev app:

```bash
spotdl web --api-only
# other terminal
npm install && npm run dev
```

Configure the frontend API base URL as needed (for example `NEXT_PUBLIC_SPOTDL_API_URL` in `apps/web/.env.local`). See [`README.full.md`](README.full.md) for architecture, repo layout, tests, and security notes.

## Disclaimer

You are responsible for complying with the terms of Spotify, YouTube, and any other provider you use. This tool is for **personal, legal use** of content you have rights to access.

## More detail

- **[README.full.md](README.full.md)** — repository structure, architecture, development, testing, integrations, and operational concerns.  
- **Internal scan (GSD):** [`.planning/codebase/`](.planning/codebase/) — generated stack, architecture, testing, and risk notes.
