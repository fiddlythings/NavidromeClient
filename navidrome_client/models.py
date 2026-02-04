"""
Data models for Navidrome API responses.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class Artist:
    """Represents an artist in Navidrome."""
    id: str
    name: str
    album_count: int = 0
    song_count: int = 0
    play_count: int = 0
    starred: bool = False
    starred_at: Optional[datetime] = None
    rating: int = 0
    music_brainz_id: Optional[str] = None
    sort_name: Optional[str] = None
    genres: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Artist":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            album_count=data.get("albumCount", 0),
            song_count=data.get("songCount", 0),
            play_count=data.get("playCount", 0),
            starred=data.get("starred", False),
            starred_at=_parse_datetime(data.get("starredAt")),
            rating=data.get("rating", 0),
            music_brainz_id=data.get("musicBrainzId"),
            sort_name=data.get("sortName"),
            genres=[g.get("name", g) if isinstance(g, dict) else g
                    for g in data.get("genres", [])],
        )


@dataclass
class Album:
    """Represents an album in Navidrome."""
    id: str
    name: str
    artist: str
    artist_id: str
    song_count: int = 0
    duration: int = 0  # seconds
    year: Optional[int] = None
    genre: Optional[str] = None
    genres: List[str] = field(default_factory=list)
    play_count: int = 0
    play_date: Optional[datetime] = None
    starred: bool = False
    starred_at: Optional[datetime] = None
    rating: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    music_brainz_id: Optional[str] = None
    compilation: bool = False
    paths: Optional[List[str]] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Album":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", data.get("album", "")),
            artist=data.get("artist", data.get("albumArtist", "")),
            artist_id=data.get("artistId", data.get("albumArtistId", "")),
            song_count=data.get("songCount", 0),
            duration=data.get("duration", 0),
            year=data.get("year") or data.get("maxYear"),
            genre=data.get("genre"),
            genres=[g.get("name", g) if isinstance(g, dict) else g
                    for g in data.get("genres", [])],
            play_count=data.get("playCount", 0),
            play_date=_parse_datetime(data.get("playDate")),
            starred=data.get("starred", False),
            starred_at=_parse_datetime(data.get("starredAt")),
            rating=data.get("rating", 0),
            created_at=_parse_datetime(data.get("createdAt")),
            updated_at=_parse_datetime(data.get("updatedAt")),
            music_brainz_id=data.get("musicBrainzId"),
            compilation=data.get("compilation", False),
            paths=data.get("paths"),
        )


@dataclass
class Song:
    """Represents a song/track in Navidrome."""
    id: str
    title: str
    album: str
    album_id: str
    artist: str
    artist_id: str
    path: str
    duration: int = 0  # seconds
    track_number: int = 0
    disc_number: int = 1
    year: Optional[int] = None
    genre: Optional[str] = None
    genres: List[str] = field(default_factory=list)
    size: int = 0  # bytes
    bit_rate: int = 0  # kbps
    sample_rate: int = 0  # Hz
    bit_depth: int = 0
    channels: int = 2
    suffix: str = ""  # file extension
    play_count: int = 0
    play_date: Optional[datetime] = None
    starred: bool = False
    starred_at: Optional[datetime] = None
    rating: int = 0
    comment: Optional[str] = None
    lyrics: Optional[str] = None
    music_brainz_id: Optional[str] = None
    has_cover_art: bool = False
    compilation: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    album_artist: Optional[str] = None
    album_artist_id: Optional[str] = None

    # ReplayGain
    rg_track_gain: Optional[float] = None
    rg_track_peak: Optional[float] = None
    rg_album_gain: Optional[float] = None
    rg_album_peak: Optional[float] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Song":
        return cls(
            id=data.get("id", ""),
            title=data.get("title", ""),
            album=data.get("album", ""),
            album_id=data.get("albumId", ""),
            artist=data.get("artist", ""),
            artist_id=data.get("artistId", ""),
            path=data.get("path", ""),
            duration=data.get("duration", 0),
            track_number=data.get("trackNumber", 0),
            disc_number=data.get("discNumber", 1),
            year=data.get("year"),
            genre=data.get("genre"),
            genres=[g.get("name", g) if isinstance(g, dict) else g
                    for g in data.get("genres", [])],
            size=data.get("size", 0),
            bit_rate=data.get("bitRate", 0),
            sample_rate=data.get("sampleRate", data.get("samplingRate", 0)),
            bit_depth=data.get("bitDepth", 0),
            channels=data.get("channels", data.get("channelCount", 2)),
            suffix=data.get("suffix", ""),
            play_count=data.get("playCount", 0),
            play_date=_parse_datetime(data.get("playDate")),
            starred=data.get("starred", False),
            starred_at=_parse_datetime(data.get("starredAt")),
            rating=data.get("rating", 0),
            comment=data.get("comment"),
            lyrics=data.get("lyrics"),
            music_brainz_id=data.get("musicBrainzId"),
            has_cover_art=data.get("hasCoverArt", False),
            compilation=data.get("compilation", False),
            created_at=_parse_datetime(data.get("createdAt")),
            updated_at=_parse_datetime(data.get("updatedAt")),
            album_artist=data.get("albumArtist"),
            album_artist_id=data.get("albumArtistId"),
            rg_track_gain=data.get("rgTrackGain"),
            rg_track_peak=data.get("rgTrackPeak"),
            rg_album_gain=data.get("rgAlbumGain"),
            rg_album_peak=data.get("rgAlbumPeak"),
        )


@dataclass
class Playlist:
    """Represents a playlist in Navidrome."""
    id: str
    name: str
    owner_id: str
    owner_name: str = ""
    song_count: int = 0
    duration: int = 0  # seconds
    public: bool = False
    comment: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    rules: Optional[dict] = None  # For smart playlists

    @classmethod
    def from_dict(cls, data: dict) -> "Playlist":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            owner_id=data.get("ownerId", data.get("owner", "")),
            owner_name=data.get("ownerName", ""),
            song_count=data.get("songCount", 0),
            duration=data.get("duration", 0),
            public=data.get("public", False),
            comment=data.get("comment"),
            created_at=_parse_datetime(data.get("createdAt")),
            updated_at=_parse_datetime(data.get("updatedAt")),
            rules=data.get("rules"),
        )


@dataclass
class User:
    """Represents a user in Navidrome."""
    id: str
    username: str
    name: str = ""
    email: Optional[str] = None
    is_admin: bool = False
    last_login_at: Optional[datetime] = None
    last_access_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=data.get("id", ""),
            username=data.get("userName", data.get("username", "")),
            name=data.get("name", ""),
            email=data.get("email"),
            is_admin=data.get("isAdmin", False),
            last_login_at=_parse_datetime(data.get("lastLoginAt")),
            last_access_at=_parse_datetime(data.get("lastAccessAt")),
            created_at=_parse_datetime(data.get("createdAt")),
            updated_at=_parse_datetime(data.get("updatedAt")),
        )


def _parse_datetime(value) -> Optional[datetime]:
    """Parse ISO-8601 datetime string to datetime object."""
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    try:
        # Handle various ISO-8601 formats
        value = value.replace("Z", "+00:00")
        if "." in value:
            # Truncate microseconds if too long
            parts = value.split(".")
            if len(parts) == 2:
                frac, tz = parts[1].split("+") if "+" in parts[1] else (parts[1].rstrip("Z"), "")
                frac = frac[:6]  # Max 6 digits for microseconds
                value = f"{parts[0]}.{frac}"
                if tz:
                    value += f"+{tz}"
        return datetime.fromisoformat(value)
    except (ValueError, AttributeError):
        return None
