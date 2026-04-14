"""Songs and search API routes."""

import logging
from dataclasses import asdict
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from spotipy.exceptions import SpotifyException

from spotdl.types.album import Album
from spotdl.types.artist import Artist
from spotdl.types.playlist import Playlist, PlaylistError
from spotdl.types.song import Song, SongError
from spotdl.utils.search import get_search_results
from spotdl.utils.spotify import SpotifyClient

router = APIRouter()
logger = logging.getLogger(__name__)

ARTIST_ALBUMS_LIMIT = 30

# User-facing (VI): do not blame "private only" — public playlists can still 403.
_SPOTIFY_403_PLAYLIST_HINT = (
    "Spotify từ chối đọc danh sách track playlist (403). "
    "Kiểm tra SPOTIFY_CLIENT_ID và SPOTIFY_CLIENT_SECRET trong .env, "
    "app trên Spotify Developer Dashboard, "
    "và trong app Spotify đảm bảo playlist đã Make public. "
    "Nếu vẫn lỗi, thử chạy spotdl với user_auth (OAuth) cho tài khoản sở hữu playlist."
)


def _http_exception_from_spotify(exc: SpotifyException) -> HTTPException:
    """Map Spotipy SpotifyException to FastAPI HTTPException with actionable detail."""
    status = int(exc.http_status) if exc.http_status is not None else 502
    tail = ""
    if exc.msg:
        tail = str(exc.msg).strip()
        if len(tail) > 400:
            tail = tail[:397] + "..."
    if exc.reason:
        r = str(exc.reason).strip()
        if r and r not in (tail, "None"):
            tail = f"{tail} ({r})" if tail else r

    logger.warning(
        "Spotify API error: http_status=%s code=%s msg=%s reason=%s",
        exc.http_status,
        exc.code,
        (exc.msg or "")[:500],
        exc.reason,
    )

    if status == 403:
        detail = _SPOTIFY_403_PLAYLIST_HINT
        if tail:
            detail = f"{detail} Chi tiết: {tail}"
        return HTTPException(status_code=403, detail=detail)
    if status == 401:
        return HTTPException(
            status_code=401,
            detail=(
                "Spotify từ chối xác thực (401). Kiểm tra Client ID/Secret và token "
                "(nếu dùng user_auth, đăng nhập lại)."
                + (f" Chi tiết: {tail}" if tail else "")
            ),
        )
    if status == 404:
        return HTTPException(
            status_code=404,
            detail="Không tìm thấy tài nguyên Spotify (404)."
            + (f" {tail}" if tail else ""),
        )
    if status == 429:
        retry = exc.headers.get("Retry-After") if exc.headers else None
        msg = "Spotify rate limit (429). Thử lại sau."
        if retry:
            msg += f" Retry-After: {retry}s."
        return HTTPException(status_code=429, detail=msg)

    return HTTPException(
        status_code=502,
        detail=f"Lỗi Spotify API ({status}). {tail}" if tail else f"Lỗi Spotify API ({status}).",
    )


def _songs_to_json(songs: List[Song]) -> List[Dict[str, Any]]:
    """Ensure frontend gets all fields (e.g. artist_id, album_name) for history/suggestions."""
    return [asdict(s) for s in songs]


@router.get("/api/url", response_model=None)
def songs_from_url(url: str) -> List[Dict[str, Any]]:
    """Search for song, playlist, artist or album on spotify using url."""
    try:
        songs: List[Song] = []
        if "playlist" in url:
            playlist = Playlist.from_url(url)
            songs = list(map(Song.from_url, playlist.urls))
            total = len(songs)
            for idx, s in enumerate(songs, start=1):
                s.list_position = idx
                s.list_length = total
                s.list_name = playlist.name
        elif "album" in url:
            album = Album.from_url(url)
            songs = list(map(Song.from_url, album.urls))
        elif "artist" in url:
            artist = Artist.from_url(url)
            songs = list(map(Song.from_url, artist.urls))
        else:
            songs = [Song.from_url(url)]
        return _songs_to_json(songs)
    except SpotifyException as exc:
        raise _http_exception_from_spotify(exc) from exc
    except PlaylistError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except SongError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/api/songs/search", response_model=None)
def query_search(query: str) -> List[Song]:
    """Parse search term and return list of Song objects."""
    return get_search_results(query)


@router.get("/api/artist/albums", response_model=None)
def artist_albums(
    artist_id: Optional[str] = None,
    artist_url: Optional[str] = None,
    include_groups: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Return list of albums for an artist: [{ name, url, image }, ...]. Use artist_id or artist_url. include_groups: 'album' or 'album,single,compilation'."""
    if not artist_id and not artist_url:
        raise HTTPException(status_code=400, detail="Provide artist_id or artist_url")
    url = artist_url if artist_url else f"https://open.spotify.com/artist/{artist_id}"
    groups = include_groups or "album,single,compilation"
    try:
        spotify_client = SpotifyClient()
        artist_albums_resp = spotify_client.artist_albums(
            url, include_groups=groups, limit=10
        )
    except SpotifyException as exc:
        raise _http_exception_from_spotify(exc) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not artist_albums_resp or not artist_albums_resp.get("items"):
        return []
    result: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for album in artist_albums_resp["items"]:
        if len(result) >= ARTIST_ALBUMS_LIMIT:
            break
        name = album.get("name") or ""
        spotify_url = (album.get("external_urls") or {}).get("spotify")
        if spotify_url and name and spotify_url not in seen:
            seen.add(spotify_url)
            image = None
            images = album.get("images") or []
            if images and len(images) > 0:
                first_img = images[0]
                image = first_img.get("url") if isinstance(first_img, dict) else None
            result.append({"name": name, "url": spotify_url, "image": image})
    while (
        len(result) < ARTIST_ALBUMS_LIMIT
        and artist_albums_resp
        and artist_albums_resp.get("next")
    ):
        artist_albums_resp = spotify_client.next(artist_albums_resp)
        if not artist_albums_resp:
            break
        for album in artist_albums_resp.get("items") or []:
            if len(result) >= ARTIST_ALBUMS_LIMIT:
                break
            name = album.get("name") or ""
            spotify_url = (album.get("external_urls") or {}).get("spotify")
            if spotify_url and name and spotify_url not in seen:
                seen.add(spotify_url)
                image = None
                images = album.get("images") or []
                if images and len(images) > 0:
                    first_img = images[0]
                    image = first_img.get("url") if isinstance(first_img, dict) else None
                result.append({"name": name, "url": spotify_url, "image": image})
    return result
