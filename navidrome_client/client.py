"""
Navidrome API Client

Provides access to both Navidrome's native REST API and Subsonic-compatible API.
"""

import hashlib
import random
import string
import time
from typing import Optional, List, Iterator, Union
from pathlib import Path

import requests

from .models import Song, Album, Artist, Playlist, User
from .exceptions import (
    NavidromeError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ServerError,
)


class NavidromeClient:
    """
    Client for Navidrome music server.

    Supports both the native REST API (for full functionality) and
    the Subsonic API (for compatibility operations like scrobbling).

    Example:
        >>> client = NavidromeClient("http://localhost:4533", "user", "password")
        >>> songs = client.get_songs(limit=10)
        >>> for song in songs:
        ...     print(f"{song.artist} - {song.title}")
    """

    def __init__(
        self,
        server: str,
        username: str,
        password: str,
        timeout: int = 30,
        retries: int = 3,
    ):
        """
        Initialize the Navidrome client.

        Args:
            server: Navidrome server URL (e.g., "http://localhost:4533")
            username: Username for authentication
            password: Password for authentication
            timeout: Request timeout in seconds
            retries: Number of retries for failed requests
        """
        self.server = server.rstrip("/")
        self.username = username
        self.password = password
        self.timeout = timeout
        self.retries = retries

        self._jwt_token: Optional[str] = None
        self._subsonic_salt: Optional[str] = None
        self._subsonic_token: Optional[str] = None

        # Subsonic API settings
        self._subsonic_api_version = "1.16.1"
        self._subsonic_client = "NavidromeClientLib"

        # Authenticate on init
        self._login()

    def _login(self) -> None:
        """Authenticate and obtain JWT token."""
        try:
            response = requests.post(
                f"{self.server}/auth/login",
                json={"username": self.username, "password": self.password},
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

            self._jwt_token = data.get("token")
            self._subsonic_salt = data.get("subsonicSalt")
            self._subsonic_token = data.get("subsonicToken")

            if not self._jwt_token:
                raise AuthenticationError("No JWT token received")

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                raise AuthenticationError("Invalid username or password")
            elif e.response.status_code == 429:
                raise RateLimitError("Login rate limit exceeded")
            raise NavidromeError(f"Login failed: {e}")
        except requests.exceptions.RequestException as e:
            raise NavidromeError(f"Connection failed: {e}")

    def _native_request(
        self,
        method: str,
        endpoint: str,
        params: dict = None,
        json_data: dict = None,
    ) -> Union[dict, list]:
        """Make a request to the native REST API."""
        url = f"{self.server}/api/{endpoint}"
        headers = {"X-ND-Authorization": f"Bearer {self._jwt_token}"}

        for attempt in range(self.retries):
            try:
                response = requests.request(
                    method,
                    url,
                    headers=headers,
                    params=params,
                    json=json_data,
                    timeout=self.timeout,
                )

                # Handle token refresh
                new_token = response.headers.get("X-ND-Authorization")
                if new_token:
                    self._jwt_token = new_token.replace("Bearer ", "")

                if response.status_code == 401:
                    self._login()  # Re-authenticate
                    continue
                elif response.status_code == 404:
                    raise NotFoundError(f"Resource not found: {endpoint}")
                elif response.status_code == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status_code >= 500:
                    if attempt < self.retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    raise ServerError(f"Server error: {response.status_code}")

                response.raise_for_status()
                return response.json() if response.text else {}

            except requests.exceptions.RequestException as e:
                if attempt < self.retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise NavidromeError(f"Request failed: {e}")

        return {}

    def _subsonic_request(self, endpoint: str, params: dict = None) -> dict:
        """Make a request to the Subsonic API."""
        url = f"{self.server}/rest/{endpoint}"

        # Generate auth params
        salt = "".join(random.choices(string.ascii_lowercase + string.digits, k=12))
        token = hashlib.md5((self.password + salt).encode()).hexdigest()

        all_params = {
            "u": self.username,
            "t": token,
            "s": salt,
            "v": self._subsonic_api_version,
            "c": self._subsonic_client,
            "f": "json",
        }
        if params:
            all_params.update(params)

        for attempt in range(self.retries):
            try:
                response = requests.get(url, params=all_params, timeout=self.timeout)
                response.raise_for_status()

                data = response.json()
                subsonic_response = data.get("subsonic-response", {})

                if subsonic_response.get("status") != "ok":
                    error = subsonic_response.get("error", {})
                    raise NavidromeError(
                        error.get("message", "Unknown Subsonic error"),
                        status_code=error.get("code"),
                    )

                return subsonic_response

            except requests.exceptions.RequestException as e:
                if attempt < self.retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise NavidromeError(f"Subsonic request failed: {e}")

        return {}

    # =========================================================================
    # Connection
    # =========================================================================

    def ping(self) -> bool:
        """Test connection to Navidrome server."""
        try:
            self._subsonic_request("ping")
            return True
        except NavidromeError:
            return False

    # =========================================================================
    # Songs
    # =========================================================================

    def get_songs(
        self,
        offset: int = 0,
        limit: int = 100,
        sort: str = "title",
        order: str = "ASC",
        title: str = None,
        artist_id: str = None,
        album_id: str = None,
        genre_id: str = None,
        starred: bool = None,
    ) -> List[Song]:
        """
        Get a list of songs.

        Args:
            offset: Starting index
            limit: Maximum number of songs to return
            sort: Field to sort by (title, artist, album, random, created_at, etc.)
            order: Sort order (ASC or DESC)
            title: Filter by title (full-text search)
            artist_id: Filter by artist ID
            album_id: Filter by album ID
            genre_id: Filter by genre ID
            starred: Filter by starred status

        Returns:
            List of Song objects
        """
        params = {
            "_start": offset,
            "_end": offset + limit,
            "_sort": sort,
            "_order": order,
        }

        if title:
            params["title"] = title
        if artist_id:
            params["artist_id"] = artist_id
        if album_id:
            params["album_id"] = album_id
        if genre_id:
            params["genre_id"] = genre_id
        if starred is not None:
            params["starred"] = starred

        data = self._native_request("GET", "song", params=params)
        return [Song.from_dict(item) for item in data] if isinstance(data, list) else []

    def get_song(self, song_id: str) -> Song:
        """Get a single song by ID."""
        data = self._native_request("GET", f"song/{song_id}")
        return Song.from_dict(data)

    def iter_songs(
        self,
        batch_size: int = 500,
        **filters,
    ) -> Iterator[Song]:
        """
        Iterate over all songs matching filters.

        Args:
            batch_size: Number of songs to fetch per request
            **filters: Same filters as get_songs()

        Yields:
            Song objects
        """
        offset = 0
        while True:
            songs = self.get_songs(offset=offset, limit=batch_size, **filters)
            if not songs:
                break
            yield from songs
            if len(songs) < batch_size:
                break
            offset += batch_size

    def find_song_by_path(self, path: str) -> Optional[Song]:
        """
        Find a song by its file path.

        Args:
            path: File path (can include /music/ prefix or not)

        Returns:
            Song if found, None otherwise
        """
        import re

        # Extract title from filename (remove track number prefix)
        filename = Path(path).stem
        title = re.sub(r"^[\d]+[\s\-\.]*", "", filename).strip()

        if not title:
            return None

        # Search by title
        songs = self.get_songs(title=title, limit=100)

        # Normalize paths for comparison
        target_path = self._normalize_path(path)

        for song in songs:
            if self._normalize_path(song.path) == target_path:
                return song

        return None

    @staticmethod
    def _normalize_path(path: str) -> str:
        """Normalize file path for comparison."""
        path = path.strip().replace("\\", "/")
        if not path.startswith("/"):
            path = "/music/" + path
        elif not path.startswith("/music/"):
            pass  # Keep other absolute paths as-is
        return path.lower()

    # =========================================================================
    # Albums
    # =========================================================================

    def get_albums(
        self,
        offset: int = 0,
        limit: int = 100,
        sort: str = "name",
        order: str = "ASC",
        name: str = None,
        artist_id: str = None,
        genre_id: str = None,
        starred: bool = None,
        recently_played: bool = None,
    ) -> List[Album]:
        """
        Get a list of albums.

        Args:
            offset: Starting index
            limit: Maximum number of albums to return
            sort: Field to sort by
            order: Sort order (ASC or DESC)
            name: Filter by album name
            artist_id: Filter by artist ID
            genre_id: Filter by genre ID
            starred: Filter by starred status
            recently_played: Filter by recently played

        Returns:
            List of Album objects
        """
        params = {
            "_start": offset,
            "_end": offset + limit,
            "_sort": sort,
            "_order": order,
        }

        if name:
            params["name"] = name
        if artist_id:
            params["artist_id"] = artist_id
        if genre_id:
            params["genre_id"] = genre_id
        if starred is not None:
            params["starred"] = starred
        if recently_played is not None:
            params["recently_played"] = recently_played

        data = self._native_request("GET", "album", params=params)
        return [Album.from_dict(item) for item in data] if isinstance(data, list) else []

    def get_album(self, album_id: str) -> Album:
        """Get a single album by ID."""
        data = self._native_request("GET", f"album/{album_id}")
        return Album.from_dict(data)

    # =========================================================================
    # Artists
    # =========================================================================

    def get_artists(
        self,
        offset: int = 0,
        limit: int = 100,
        sort: str = "name",
        order: str = "ASC",
        name: str = None,
        starred: bool = None,
    ) -> List[Artist]:
        """
        Get a list of artists.

        Args:
            offset: Starting index
            limit: Maximum number of artists to return
            sort: Field to sort by
            order: Sort order (ASC or DESC)
            name: Filter by artist name
            starred: Filter by starred status

        Returns:
            List of Artist objects
        """
        params = {
            "_start": offset,
            "_end": offset + limit,
            "_sort": sort,
            "_order": order,
        }

        if name:
            params["name"] = name
        if starred is not None:
            params["starred"] = starred

        data = self._native_request("GET", "artist", params=params)
        return [Artist.from_dict(item) for item in data] if isinstance(data, list) else []

    def get_artist(self, artist_id: str) -> Artist:
        """Get a single artist by ID."""
        data = self._native_request("GET", f"artist/{artist_id}")
        return Artist.from_dict(data)

    # =========================================================================
    # Playlists
    # =========================================================================

    def get_playlists(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> List[Playlist]:
        """Get a list of playlists."""
        params = {
            "_start": offset,
            "_end": offset + limit,
        }
        data = self._native_request("GET", "playlist", params=params)
        return [Playlist.from_dict(item) for item in data] if isinstance(data, list) else []

    def get_playlist(self, playlist_id: str) -> Playlist:
        """Get a single playlist by ID."""
        data = self._native_request("GET", f"playlist/{playlist_id}")
        return Playlist.from_dict(data)

    def create_playlist(self, name: str, song_ids: List[str] = None, public: bool = False) -> Playlist:
        """
        Create a new playlist.

        Args:
            name: Playlist name
            song_ids: List of song IDs to add
            public: Whether the playlist is public

        Returns:
            Created Playlist object
        """
        data = self._native_request(
            "POST",
            "playlist",
            json_data={
                "name": name,
                "songs": song_ids or [],
                "public": public,
            },
        )
        return Playlist.from_dict(data)

    def delete_playlist(self, playlist_id: str) -> None:
        """Delete a playlist."""
        self._native_request("DELETE", f"playlist/{playlist_id}")

    # =========================================================================
    # User Interactions (via Subsonic API)
    # =========================================================================

    def scrobble(self, song_id: str, timestamp: int = None, submission: bool = True) -> bool:
        """
        Scrobble (record a play) for a song.

        Args:
            song_id: Song ID to scrobble
            timestamp: Unix timestamp of when the song was played (milliseconds)
            submission: If True, increment play count; if False, just update "now playing"

        Returns:
            True if successful
        """
        params = {"id": song_id, "submission": str(submission).lower()}
        if timestamp:
            params["time"] = timestamp if timestamp > 1e12 else timestamp * 1000

        try:
            self._subsonic_request("scrobble", params)
            return True
        except NavidromeError:
            return False

    def star(self, song_id: str = None, album_id: str = None, artist_id: str = None) -> bool:
        """
        Star (favorite) a song, album, or artist.

        Args:
            song_id: Song ID to star
            album_id: Album ID to star
            artist_id: Artist ID to star

        Returns:
            True if successful
        """
        params = {}
        if song_id:
            params["id"] = song_id
        if album_id:
            params["albumId"] = album_id
        if artist_id:
            params["artistId"] = artist_id

        try:
            self._subsonic_request("star", params)
            return True
        except NavidromeError:
            return False

    def unstar(self, song_id: str = None, album_id: str = None, artist_id: str = None) -> bool:
        """
        Remove star from a song, album, or artist.

        Args:
            song_id: Song ID to unstar
            album_id: Album ID to unstar
            artist_id: Artist ID to unstar

        Returns:
            True if successful
        """
        params = {}
        if song_id:
            params["id"] = song_id
        if album_id:
            params["albumId"] = album_id
        if artist_id:
            params["artistId"] = artist_id

        try:
            self._subsonic_request("unstar", params)
            return True
        except NavidromeError:
            return False

    def set_rating(self, song_id: str, rating: int) -> bool:
        """
        Set rating for a song.

        Args:
            song_id: Song ID to rate
            rating: Rating value (1-5, or 0 to remove rating)

        Returns:
            True if successful
        """
        if not 0 <= rating <= 5:
            raise ValueError("Rating must be between 0 and 5")

        try:
            self._subsonic_request("setRating", {"id": song_id, "rating": rating})
            return True
        except NavidromeError:
            return False

    # =========================================================================
    # Streaming
    # =========================================================================

    def get_stream_url(
        self,
        song_id: str,
        max_bit_rate: int = None,
        format: str = None,
    ) -> str:
        """
        Get streaming URL for a song.

        Args:
            song_id: Song ID
            max_bit_rate: Maximum bitrate in kbps (for transcoding)
            format: Target format (e.g., "mp3", "opus")

        Returns:
            Full URL for streaming the song
        """
        salt = "".join(random.choices(string.ascii_lowercase + string.digits, k=12))
        token = hashlib.md5((self.password + salt).encode()).hexdigest()

        params = {
            "id": song_id,
            "u": self.username,
            "t": token,
            "s": salt,
            "v": self._subsonic_api_version,
            "c": self._subsonic_client,
        }

        if max_bit_rate:
            params["maxBitRate"] = max_bit_rate
        if format:
            params["format"] = format

        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.server}/rest/stream?{query}"

    def get_cover_art_url(self, cover_id: str, size: int = None) -> str:
        """
        Get cover art URL.

        Args:
            cover_id: Cover art ID (usually song/album ID prefixed with "mf-")
            size: Image size in pixels

        Returns:
            Full URL for the cover art
        """
        salt = "".join(random.choices(string.ascii_lowercase + string.digits, k=12))
        token = hashlib.md5((self.password + salt).encode()).hexdigest()

        params = {
            "id": cover_id,
            "u": self.username,
            "t": token,
            "s": salt,
            "v": self._subsonic_api_version,
            "c": self._subsonic_client,
        }

        if size:
            params["size"] = size

        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.server}/rest/getCoverArt?{query}"

    # =========================================================================
    # Music Folders
    # =========================================================================

    def get_music_folders(self) -> List[dict]:
        """
        Get list of music folders (libraries).

        Returns:
            List of dicts with 'id' and 'name' keys
        """
        response = self._subsonic_request("getMusicFolders")
        folders = response.get("musicFolders", {}).get("musicFolder", [])
        return folders if isinstance(folders, list) else [folders] if folders else []
