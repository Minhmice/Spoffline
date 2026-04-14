# Technology Stack

**Analysis Date:** 2026-04-13

## Languages

**Primary:**

- Python 3.10–3.13 — entire `spotdl/` package, CLI, web API, download pipeline (`requires-python = ">=3.10,<3.14"` in `pyproject.toml`).

**Secondary:**

- TypeScript / JavaScript — Next.js app under `apps/web/` (`apps/web/package.json`, `apps/web/tsconfig` implied by Next tooling).

## Runtime

**Environment:**

- CPython (version constrained by `pyproject.toml`).

**Package Manager:**

- **Python:** `uv` is the documented install path in `README.md` (`uv sync` from repo root). A `uv.lock` file is present at the repository root for reproducible resolves.
- **Alternative:** editable install via `pip install -e .` as noted in `README.md`.
- **Node.js:** `npm` for `apps/web` (`README.md`: `cd apps/web` then `npm install`).

**Build backend (Python packaging):**

- **Hatchling** — `[build-system]` in `pyproject.toml`: `requires = ["hatchling"]`, `build-backend = "hatchling.build"`.

## Frameworks

**Core (CLI + library):**

- **spotdl** `4.4.3` — project name and version in `pyproject.toml`; console entry `spotdl = "spotdl:console_entry_point"` under `[project.scripts]`.

**Web / API (Python):**

- **FastAPI** `>=0.103.0,<0.104` — assembled in `spotdl/api/app.py` (`create_router`), mounted from `spotdl/console/web.py`.
- **Uvicorn** `>=0.23.2,<0.24` — ASGI server started in `spotdl/console/web.py`.

**Web (frontend):**

- **Next.js** `15.1.9` — `apps/web/package.json` (`next`, scripts `next dev --turbopack`, `next build`, `next start`).
- **React** `^19.0.0` / **react-dom** `^19.0.0` — `apps/web/package.json`.
- **Tailwind CSS** `^3.4.17` — `apps/web/package.json` devDependency; config in `apps/web/tailwind.config.ts`, `apps/web/postcss.config.mjs`.

**Testing (dev only):**

- **pytest** and plugins — `[dependency-groups]` `dev` in `pyproject.toml` (e.g. `pytest`, `pytest-asyncio`, `pytest-mock`, `pytest-cov`, `vcrpy`, `pytest-recording`).

**Docs / quality (dev only):**

- **Black**, **isort**, **pylint**, **mypy**, **mkdocs** (+ Material, mkdocstrings) — `dev` group in `pyproject.toml`.

## Key Dependencies

**Critical (runtime, by category):**

- **Spotify metadata:** `spotipy>=2.24.0,<3` — `pyproject.toml`; wrapper in `spotdl/utils/spotify.py`.
- **YouTube / YT Music / download:** `ytmusicapi`, `pytube`, `yt-dlp` — `pyproject.toml`; providers and downloader in `spotdl/providers/audio/`, `spotdl/download/downloader.py`.
- **Audio / hosting providers:** `soundcloud-v2` — SoundCloud provider `spotdl/providers/audio/soundcloud.py`.
- **Lyrics:** `syncedlyrics` plus in-repo providers under `spotdl/providers/lyrics/` — `pyproject.toml`, `spotdl/providers/lyrics/__init__.py`.
- **Tags / filenames / UX:** `mutagen`, `python-slugify[unidecode]`, `rapidfuzz`, `rich`, `beautifulsoup4`, `requests` — `pyproject.toml`.
- **Web stack:** `fastapi`, `uvicorn`, `pydantic`, `websockets~=14.1` — `pyproject.toml`; WebSocket handler `spotdl/api/ws.py`.
- **Paths / config:** `platformdirs` — `pyproject.toml`; config helpers `spotdl/utils/config.py`.

**Infrastructure:**

- **FFmpeg** — not a Python wheel; required at runtime. Detection/download helpers in `spotdl/utils/ffmpeg.py`; `README.md` documents `--download-ffmpeg` and system install.

## Configuration

**Environment:**

- Spotify and web output paths are configured via `.env` / `config.json` and CLI flags as described in `README.md` (do not commit secrets). Example template may exist as `config.json.example` at repo root.

**Build:**

- Python: `pyproject.toml` + `hatchling`.
- Frontend: `apps/web/next.config.mjs`, `apps/web/package.json`.

## Platform Requirements

**Development:**

- Python in the supported range; `uv` or `pip` for the package; Node.js for `apps/web`; FFmpeg available or installable per `README.md` / `spotdl/utils/ffmpeg.py`.
- **Dev script coupling:** `apps/web/scripts/start-backend.js` expects a project `.venv` under the repo parent with `spotdl` or `python -m spotdl` to run `web --api-only` on port 8800.

**Production:**

- Not a single fixed deploy target in-repo; typical pattern is CLI/local use or running `spotdl web` / API + optional `apps/web` per `README.md`.

## Install and run (prescriptive)

**Install Python package from source:**

```bash
cd spotify-downloader
uv sync
```

(or `pip install -e .` per `README.md`.)

**FFmpeg:** follow `README.md` (`spotdl --download-ffmpeg` or OS package manager).

**Bundled web UI:**

```bash
spotdl web
```

**API-only + Next.js (per `README.md` and `apps/web/package.json`):**

```bash
spotdl web --api-only
```

In another terminal:

```bash
cd apps/web
npm install
npm run dev
```

`npm run dev` runs `concurrently` with `dev:api` (`apps/web/scripts/start-backend.js`) and `next dev --turbopack`. Frontend may use `NEXT_PUBLIC_SPOTDL_API_URL` in `apps/web/.env.local` as documented in `README.md`.

---

*Stack analysis: 2026-04-13*
