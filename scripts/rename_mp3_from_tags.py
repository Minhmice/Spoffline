#!/usr/bin/env python3
"""
Rename MP3 files to: {track:02d}. {title} - {artists}.mp3
using ID3 tags (TRCK, TIT2, TPE1). Artists in TPE1 may use id3_separator (default /).

If TRCK is missing but WOAS (Spotify track URL) is present, metadata can be fetched
from Spotify (--fetch-missing-track, on by default).

Run from repository root:
  python scripts/rename_mp3_from_tags.py "downloads/CAN'T RUSH GREATNESS"
  python scripts/rename_mp3_from_tags.py "downloads/CAN'T RUSH GREATNESS" --apply
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import uuid
from pathlib import Path
from typing import List, Optional, Tuple

from mutagen.id3 import ID3
from mutagen.mp3 import MP3

# Spotify search returns 400 "Invalid limit" for some long queries when limit > 10.
_SEARCH_LIMIT = 10


def sanitize_string(string: str) -> str:
    """Match spotdl.utils.formatter.sanitize_string (Windows-safe filenames)."""
    output = string
    output = "".join(char for char in output if char not in "/?\\*|<>")
    output = output.replace('"', "'").replace(":", "-")
    return output


def _tpe1_to_artist_list(frame, id3_separator: str) -> List[str]:
    if frame is None:
        return []
    raw = frame.text
    if raw is None:
        return []
    if isinstance(raw, str):
        chunks = [raw]
    else:
        chunks = list(raw)
    parts: List[str] = []
    for item in chunks:
        if not isinstance(item, str):
            continue
        for segment in item.split(id3_separator):
            s = segment.strip()
            if s and s not in parts:
                parts.append(s)
    return parts


def _load_dotenv_cwd() -> None:
    """Load SPOTIFY_* from .env in cwd (same idea as spotdl console)."""
    env_path = Path.cwd() / ".env"
    if not env_path.exists():
        return
    try:
        with open(env_path, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, _, value = line.partition("=")
                    key, value = key.strip(), value.strip()
                    if key.startswith("SPOTIFY_") and value:
                        os.environ[key] = value.strip('"').strip("'")
    except OSError:
        pass


_spotify_initialized = False


def _ensure_spotify() -> None:
    """Initialize Spotify API client (client credentials)."""
    global _spotify_initialized
    if _spotify_initialized:
        return
    _load_dotenv_cwd()
    from spotdl.utils.config import SPOTIFY_OPTIONS
    from spotdl.utils.spotify import SpotifyClient

    opts = dict(SPOTIFY_OPTIONS)
    client_id = os.environ.get("SPOTIFY_CLIENT_ID") or opts["client_id"]
    client_secret = os.environ.get("SPOTIFY_CLIENT_SECRET") or opts["client_secret"]
    SpotifyClient.init(
        client_id=client_id,
        client_secret=client_secret,
        user_auth=opts["user_auth"],
        no_cache=opts["no_cache"],
        headless=opts["headless"],
        max_retries=opts["max_retries"],
        use_cache_file=opts["use_cache_file"],
        auth_token=opts["auth_token"],
        cache_path=opts["cache_path"],
    )
    _spotify_initialized = True


def _woas_url(tags: ID3) -> Optional[str]:
    woas = tags.get("WOAS") if tags else None
    if woas is None:
        return None
    url = getattr(woas, "url", None)
    if url:
        return str(url)
    if woas.text:
        t0 = woas.text[0] if isinstance(woas.text, list) else woas.text
        return str(t0).strip() or None
    return None


def _meta_from_spotify_track_url(url: str) -> Tuple[int, str, str]:
    from spotdl.types.song import Song, SongError

    try:
        song = Song.from_url(url)
    except SongError as exc:
        raise ValueError(f"spotify: {exc}") from exc
    artists_str = ", ".join(song.artists)
    return song.track_number, song.name, artists_str


def _parse_spotdl_filename_stem(stem: str) -> Tuple[List[str], str]:
    """
    Parse ``{artists} - {title}`` (legacy) or older spotdl filenames (first `` - `` splits
    combined artists from title). ``Artists`` may use ``", "`` between names.
    """
    sep = " - "
    if sep not in stem:
        raise ValueError(
            f"cannot parse filename (expected 'Artist(s) - Title' with {sep!r})"
        )
    left, title = stem.split(sep, 1)
    title = title.strip()
    if not title:
        raise ValueError("empty title from filename")
    left = left.strip()
    if not left:
        raise ValueError("empty artist part from filename")
    if ", " in left:
        artists = [a.strip() for a in left.split(", ") if a.strip()]
    else:
        artists = [left]
    if not artists:
        raise ValueError("no artists parsed from filename")
    return artists, title


def _parse_numbered_export_stem(stem: str) -> Optional[Tuple[List[str], str]]:
    """
    Parse ``NN. Title - Artist1, Artist2`` (output of this script). Uses the last
    `` - `` so titles containing `` - `` still work when artists use ``, ``.
    """
    m = re.match(r"^\d+\.\s+(.+)$", stem)
    if not m:
        return None
    rest = m.group(1).strip()
    if " - " not in rest:
        return None
    title_part, artists_part = rest.rsplit(" - ", 1)
    title_part = title_part.strip()
    artists_part = artists_part.strip()
    if not title_part or not artists_part:
        return None
    artists = [a.strip() for a in artists_part.split(", ") if a.strip()]
    if not artists:
        return None
    return artists, title_part


def _meta_from_spotify_search(
    title: str, artists: List[str], album_hint: str
) -> Tuple[int, str, str]:
    """
    Resolve track via Spotify search when TRCK/WOAS are missing.
    Uses album folder name as album hint when it differs from the primary artist name.
    """
    from rapidfuzz import fuzz
    from spotdl.utils.spotify import SpotifyClient

    if not artists:
        raise ValueError("no artists for search fallback")
    _ensure_spotify()
    client = SpotifyClient()
    primary = artists[0]

    def esc(s: str) -> str:
        return (s or "").replace('"', " ").strip()

    ah = esc(album_hint)
    primary_e = esc(primary)
    title_e = esc(title)

    queries: List[str] = []
    if ah and ah.lower() != primary_e.lower():
        queries.append(f'artist:"{primary_e}" album:"{ah}" track:"{title_e}"')
    queries.append(f'artist:"{primary_e}" track:"{title_e}"')

    seen: set[str] = set()
    items: List[dict] = []
    for q in queries:
        res = client.search(q, type="track", limit=_SEARCH_LIMIT)
        for it in (res or {}).get("tracks", {}).get("items") or []:
            tid = it.get("id")
            if tid and tid not in seen:
                seen.add(tid)
                items.append(it)

    if not items:
        raise ValueError(f"spotify search returned no tracks for {title!r}")

    ah_lower = ah.lower() if ah else ""
    best: Optional[dict] = None
    best_score = -1.0
    for it in items:
        name = (it.get("name") or "").strip()
        al_name = ((it.get("album") or {}).get("name") or "").strip()
        score = float(fuzz.token_set_ratio(title.lower(), name.lower()))
        if ah_lower:
            al_l = al_name.lower()
            if ah_lower == al_l:
                score += 50.0
            elif ah_lower in al_l or al_l in ah_lower:
                score += 30.0
            elif fuzz.partial_ratio(ah_lower, al_l) > 85:
                score += 15.0
        if score > best_score:
            best_score = score
            best = it

    if best is None or best_score < 78.0:
        raise ValueError(
            f"spotify search too ambiguous for {title!r} (best score {best_score:.0f})"
        )

    url = best["external_urls"]["spotify"]
    return _meta_from_spotify_track_url(url)


def _read_mp3_meta(
    path: Path, id3_separator: str, fetch_missing_track: bool, album_hint: str
) -> Tuple[int, str, str]:
    audio = MP3(path, ID3=ID3)
    tags = audio.tags

    track_num: Optional[int] = None
    if tags:
        trck = tags.get("TRCK")
        if trck is not None and trck.text:
            trck_s = trck.text[0] if isinstance(trck.text, list) else str(trck.text)
            track_part = trck_s.split("/")[0].strip()
            if track_part.isdigit():
                track_num = int(track_part)

    title: Optional[str] = None
    artists: List[str] = []
    if tags:
        tit2 = tags.get("TIT2")
        if tit2 is not None and tit2.text:
            title = tit2.text[0] if isinstance(tit2.text, list) else str(tit2.text)
            title = str(title).strip() or None
        artists = _tpe1_to_artist_list(tags.get("TPE1"), id3_separator)

    if not title or not artists:
        numbered = _parse_numbered_export_stem(path.stem)
        if numbered:
            fn_artists, fn_title = numbered
            if not title:
                title = fn_title
            if not artists:
                artists = fn_artists
    if not title or not artists:
        try:
            fn_artists, fn_title = _parse_spotdl_filename_stem(path.stem)
        except ValueError as exc:
            raise ValueError(
                f"missing TIT2/TPE1 and invalid filename for parsing: {exc}"
            ) from exc
        if not title:
            title = fn_title
        if not artists:
            artists = fn_artists

    if not title:
        raise ValueError("empty title")
    if not artists:
        raise ValueError("missing artists")

    artists_str = ", ".join(artists)

    if track_num is not None:
        return track_num, title, artists_str

    if not fetch_missing_track:
        raise ValueError("missing TRCK")

    if tags:
        spotify_url = _woas_url(tags)
        if spotify_url and "open.spotify.com" in spotify_url and "track" in spotify_url:
            _ensure_spotify()
            return _meta_from_spotify_track_url(spotify_url)

    return _meta_from_spotify_search(title, artists, album_hint)


def build_target_name(track_num: int, title: str, artists_str: str, ext: str) -> str:
    stem = f"{track_num:02d}. {title} - {artists_str}"
    return sanitize_string(stem) + ext


def collect_plan(
    directory: Path,
    id3_separator: str,
    fetch_missing_track: bool,
    album_hint: str,
) -> List[Tuple[Path, Path, Optional[str]]]:
    """
    Returns list of (source, target, error).
    If error is not None, target is a dummy and should be skipped.
    """
    mp3s = sorted(directory.glob("*.mp3"))
    rows: List[Tuple[Path, Path, Optional[str]]] = []
    used_targets: dict[str, Path] = {}

    for path in mp3s:
        try:
            track_num, title, artists_str = _read_mp3_meta(
                path, id3_separator, fetch_missing_track, album_hint
            )
        except ValueError as exc:
            rows.append((path, path, str(exc)))
            continue

        new_name = build_target_name(track_num, title, artists_str, path.suffix.lower())
        target = directory / new_name
        if new_name in used_targets and used_targets[new_name] != path:
            rows.append(
                (path, target, f"duplicate target name: {new_name!r}")
            )
            continue
        used_targets[new_name] = path

        if path.name == new_name:
            rows.append((path, target, None))  # no-op success
            continue

        rows.append((path, target, None))

    return rows


def run_rename(
    directory: Path,
    id3_separator: str,
    apply: bool,
    fetch_missing_track: bool,
    album_hint: Optional[str],
) -> int:
    hint = album_hint if album_hint is not None else directory.name
    plan = collect_plan(directory, id3_separator, fetch_missing_track, hint)
    errors = [r for r in plan if r[2] is not None]
    ok = [r for r in plan if r[2] is None]

    for src, dst, err in plan:
        if err:
            print(f"SKIP {src.name}: {err}")
        elif src.resolve() == dst.resolve():
            print(f"OK   (unchanged) {src.name}")
        else:
            print(f"{'MOVE' if apply else 'PLAN'} {src.name}")
            print(f"  -> {dst.name}")

    if errors:
        print(f"\n{len(errors)} file(s) skipped due to errors.", file=sys.stderr)

    if not apply:
        print("\nDry run only. Pass --apply to rename.")
        return 1 if errors else 0

    # Two-phase rename to avoid collisions
    tmp_paths: List[Tuple[Path, Path]] = []
    token = uuid.uuid4().hex[:12]
    for src, dst, err in ok:
        if err or src.resolve() == dst.resolve():
            continue
        tmp = src.with_name(f"{src.stem}.__rntmp_{token}__{src.suffix}")
        src.rename(tmp)
        tmp_paths.append((tmp, dst))

    for tmp, dst in tmp_paths:
        if dst.exists():
            # restore: move tmp back to original names is complex; avoid
            raise SystemExit(f"Refusing to overwrite existing file: {dst}")
        tmp.rename(dst)

    print(f"\nRenamed {len(tmp_paths)} file(s).")
    return 1 if errors else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory",
        type=Path,
        help="Folder containing .mp3 files",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Perform renames (default is dry run)",
    )
    parser.add_argument(
        "--id3-separator",
        default="/",
        help="Artist separator inside TPE1 (spotdl default: /)",
    )
    parser.add_argument(
        "--fetch-missing-track",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="If TRCK is missing, resolve track # / title / artists from WOAS via Spotify API (default: true)",
    )
    parser.add_argument(
        "--album-hint",
        default=None,
        metavar="NAME",
        help=(
            "Album name for Spotify search when TRCK is missing (default: folder name). "
            "Use empty string --album-hint \"\" if the folder is named after an artist, not an album."
        ),
    )
    args = parser.parse_args()

    directory = args.directory.resolve()
    if not directory.is_dir():
        print(f"Not a directory: {directory}", file=sys.stderr)
        sys.exit(2)

    album_arg: Optional[str]
    if args.album_hint is None:
        album_arg = None
    else:
        album_arg = args.album_hint

    code = run_rename(
        directory,
        args.id3_separator,
        apply=args.apply,
        fetch_missing_track=args.fetch_missing_track,
        album_hint=album_arg,
    )
    sys.exit(code)


if __name__ == "__main__":
    main()
