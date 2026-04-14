# Testing Patterns

**Analysis Date:** 2026-04-13

## Test Framework

**Runner:**
- **pytest** `>=8.3.3,<9` (dev dependency group in `pyproject.toml`).
- Config: `[tool.pytest.ini_options]` in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
markers = [
    "vcr",
]
```

**Assertion library:**
- Plain `assert` statements (pytest style).

**Run commands:**

```bash
uv sync
pytest
pytest --cov=spotdl
```

**Prerequisites (from `tests/README.md`):**
- FFmpeg installed on the system PATH.
- Python deps via `uv sync` (or `pip install uv` then `uv sync` as documented in `tests/README.md`).

## Test file organization

**Location:**
- All tests under `tests/`, grouped by concern: `tests/types/`, `tests/utils/`, `tests/providers/audio/`, `tests/providers/lyrics/`, `tests/console/`, plus root-level modules such as `tests/test_main.py`, `tests/test_matching.py`, `tests/test_init.py`.

**Naming:**
- Files: `test_<area>.py`.
- Functions: `test_<behavior>`.

**Structure:**

```
tests/
├── conftest.py              # shared fixtures and session setup
├── README.md                # how to run tests and VCR notes
├── console/
├── providers/
│   ├── audio/
│   │   └── cassettes/       # VCR YAML per test module
│   └── lyrics/
│       └── cassettes/
├── types/
│   └── cassettes/
├── utils/
│   └── cassettes/
└── ...
```

## Test structure

**Suite organization:**

```python
def test_song_init():
    """
    Test if Song class is initialized correctly.
    """

    song = Song(...)
    assert song.name == "test"
```

**Patterns:**
- **Session-wide setup:** `tests/conftest.py` initializes Spotify client credentials and calls `init_logging("MATCH")` at import time so networked helpers behave consistently; define `patch_dependencies` as a pytest fixture for tests that need subprocess/Spotify/downloader behavior patched (opt-in by adding `patch_dependencies` to the test function signature — see `tests/utils/test_spotify.py`).
- **Parametrization:** `@pytest.mark.parametrize` for CLI switches and table-driven cases (`tests/console/test_entry_point.py`, `tests/test_matching.py`).
- **ANSI cleanup:** `clean_ansi_sequence` in `tests/conftest.py` for assertions on console output when needed.

## Mocking

**Framework:** `pytest-mock` (`mocker` fixture), `monkeypatch`, and `pyfakefs` (dev dependencies per `pyproject.toml`).

**Patterns:**

```python
@pytest.fixture()
def patch_dependencies(mocker, monkeypatch):
    monkeypatch.setattr(SpotifyClient, "init", new_initialize)
    monkeypatch.setattr(subprocess, "Popen", fake_create_subprocess_exec)
    ...
    mocker.patch.object(Downloader, "download_song", autospec=True)
```

**What to mock:**
- External processes (ffmpeg via `subprocess.Popen`), heavy download methods on `Downloader`, and Spotify initialization when using `patch_dependencies`.

**What NOT to mock:**
- Logic under test inside `spotdl` when writing unit tests; for HTTP, prefer VCR cassettes (below) over ad-hoc mocks unless isolating a pure function.

## Fixtures and factories

**Test data:**
- Construct Pydantic/dataclass-style models inline (for example `Song(...)` in `tests/types/test_song.py`).
- VCR-backed tests rely on recorded HTTP responses, not live factories.

**Location:**
- Shared fixtures: `tests/conftest.py`.
- Per-area tests colocate with optional `cassettes/` subdirectories.

## Coverage

**Requirements:** Not enforced in `pyproject.toml` (no coverage threshold detected).

**View coverage:**

```bash
pytest --cov=spotdl
```

## Test types

**Unit tests:**
- Fast tests for formatters, parsing, and model initialization without network (`tests/utils/test_logging.py`, parts of `tests/types/test_song.py`).

**Integration-style tests:**
- Tests hitting Spotify or other HTTP APIs use **`@pytest.mark.vcr()`** from **pytest-recording** / **vcrpy** (dev deps in `pyproject.toml`). Cassettes are YAML files under `tests/**/cassettes/<test_file_stem>/` (for example `tests/types/cassettes/test_song/test_song_from_url.yaml`).

**E2E tests:**
- Not a separate framework; CLI behavior is exercised via `console_entry_point` and `capsys` (`tests/console/test_entry_point.py`).

## VCR markers and network

**Marker registration:** `vcr` is declared under `[tool.pytest.ini_options].markers` in `pyproject.toml` so unknown-marker warnings are avoided.

**Usage:** Apply `@pytest.mark.vcr()` to tests that record or replay HTTP (examples in `tests/types/test_song.py`, `tests/utils/test_search.py`, `tests/utils/test_github.py`, `tests/providers/audio/test_ytmusic.py`, `tests/providers/lyrics/test_genius.py`). Some tests keep `@pytest.mark.vcr()` commented when temporarily bypassing recording (search the codebase for `# @pytest.mark.vcr()`).

**Disabling VCR (live network):**

```bash
pytest --disable-vcr
```

Use this periodically to validate behavior against real services (`tests/README.md`).

**Refreshing cassettes:** When upstream responses change, delete the relevant trees under `tests/*/cassettes` (see `tests/README.md`: pattern `tests/*/cassettes`) and run `pytest` **without** `--disable-vcr` so new recordings are captured.

**Recording note:** `pyproject.toml` does not define extra pytest-recording options (for example `record_mode`); rely on plugin defaults unless project CI documents overrides.

## Common patterns

**Async testing:**
- `asyncio_mode = "auto"` allows async tests without per-test decorators when pytest-asyncio applies; async tests appear in broader suites as needed.

**Error testing:**

```python
with pytest.raises(TypeError):
    Song(...)  # type: ignore

with pytest.raises(SystemExit):
    console_entry_point()
```

**Imports in tests:**
- Prefer `from spotdl...` and `from tests.conftest import ...` for shared helpers (`tests/console/test_entry_point.py`).

---

*Testing analysis: 2026-04-13*
