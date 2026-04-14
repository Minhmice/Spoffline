# Coding Conventions

**Analysis Date:** 2026-04-13

## Naming Patterns

**Files:**
- Library code lives under `spotdl/` with lowercase module names and underscores (`snake_case.py`).
- Test modules mirror package areas: `tests/types/`, `tests/utils/`, `tests/providers/audio/`, `tests/providers/lyrics/`, `tests/console/` — each named `test_<topic>.py`.

**Functions:**
- Public functions and methods use `snake_case` (for example `init_logging`, `from_url`, `console_entry_point`).

**Variables:**
- Instance attributes and locals use `snake_case`. Module-level loggers follow `logger = logging.getLogger(__name__)` in modules such as `spotdl/__init__.py`.

**Types:**
- Pydantic models and settings types live in `spotdl/types/` (for example `spotdl/types/options.py`, `spotdl/types/song.py`).
- `typing` module names are used (`List`, `Optional`, `Tuple`, `Union`) alongside modern constructs where present (`from __future__ import annotations` not required project-wide).

## Code Style

**Formatting:**
- **Black** is pinned in `[dependency-groups] dev` in `pyproject.toml` (`black>=24.10.0,<25`). There is no `[tool.black]` section; use Black defaults unless a future config is added.
- **EditorConfig** (`.editorconfig`): spaces, indent size 4 for most files, `max_line_length = 100` for `*.py` (editor hint; align new long lines with team norms).

**Linting:**
- **Pylint** is a dev dependency (`pylint>=3.3.1,<4`). Configured fragment in `pyproject.toml`:

```toml
[tool.pylint.format]
limit-inference-results = 0
fail-under = 9
```

- Treat `fail-under = 9` as the quality bar when running Pylint locally or in CI.

**Import sorting:**
- **isort** with Black compatibility: `[tool.isort]` sets `profile = "black"` in `pyproject.toml`. Run isort consistent with Black.

## Import Organization

**Order (observed pattern):**
1. Standard library (`import asyncio`, `from pathlib import Path`).
2. Third-party (`import pytest`, `from rich.logging import RichHandler`).
3. First-party `spotdl.*` imports.
4. In tests, imports from `tests.conftest` or other `tests.*` helpers after `spotdl` imports when needed (see `tests/console/test_entry_point.py`).

**Path aliases:**
- Not detected (no `src` layout; package import name is `spotdl` from project root after install / `uv sync`).

## Error Handling

**Patterns:**
- CLI code uses `SystemExit` for normal termination paths; tests assert that with `pytest.raises(SystemExit)` (see `tests/console/test_entry_point.py`).
- Domain validation errors use typed exceptions where defined (for example `AudioProviderError` in `spotdl/providers/audio/base.py`, referenced in `tests/test_matching.py`).
- Invalid constructor arguments are covered with `pytest.raises(TypeError)` and `# type: ignore` only where tests intentionally pass wrong types (`tests/types/test_song.py`).

## Logging

**Framework:** Standard library `logging` integrated with **Rich** (`rich.logging.RichHandler`, custom `SpotdlHandler` and `SpotdlFormatter`).

**Patterns:**
- Implement shared setup via `init_logging` in `spotdl/utils/logging.py` (quiets noisy third-party loggers, adds custom `MATCH` level, wires Rich tracebacks).
- In library entry points and orchestration code, use `logger = logging.getLogger(__name__)` and log through that logger (`spotdl/__init__.py` and similar).
- Tests that care about formatting use `SpotdlFormatter` directly (`tests/utils/test_logging.py`).

## Comments

**When to Comment:**
- Module docstrings describe purpose at the top of files (`spotdl/utils/logging.py`, `spotdl/__init__.py`).
- Test functions use docstrings to state intent (`tests/types/test_song.py`).

**Docstrings:**
- Mixed reStructuredText/Markdown-style section headers appear in user-facing class docstrings (for example `### Arguments` in `spotdl/__init__.py`). Match the style of the file you edit.

## Function Design

**Size:** Prefer focused functions; large modules exist (for example download paths) — extend with helpers rather than growing single functions when touching code.

**Parameters:** Use explicit parameters and typed options objects (`DownloaderOptions` / Pydantic-style shapes in `spotdl/types/options.py`) for grouped settings.

**Return Values:** Prefer explicit return types in signatures where they aid API clarity (`spotdl/utils/logging.py` uses `-> str`, `-> "ConsoleRenderable"`).

## Module Design

**Exports:** Many packages define `__all__` where the public API is curated (`spotdl/utils/logging.py`, `spotdl/__init__.py`).

**Barrel files:** `spotdl/types/__init__.py`, `spotdl/providers/__init__.py`, and similar re-export types and providers; prefer extending these when adding new public types or provider registrations.

## Package layout (where code belongs)

**Application / library root:** `spotdl/`
- `spotdl/types/` — domain models (song, album, playlist, options).
- `spotdl/providers/audio/` and `spotdl/providers/lyrics/` — provider implementations.
- `spotdl/download/` — download orchestration.
- `spotdl/console/` — CLI commands and entry flow.
- `spotdl/api/` — FastAPI app, routes, WebSocket helpers.
- `spotdl/utils/` — cross-cutting utilities (config, search, Spotify client, logging, ffmpeg).

**New feature:** Add implementation under the closest package above; add tests under the matching `tests/` subtree.

**Static typing checks:** `mypy` is listed in dev dependencies but there is no `[tool.mypy]` block in `pyproject.toml`. Run Mypy with explicit paths or a local config if you introduce stricter typing.

---

*Convention analysis: 2026-04-13*
