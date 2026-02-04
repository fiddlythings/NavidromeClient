# Navidrome Client Library

A Python client library for interacting with [Navidrome](https://www.navidrome.org/) music server.

## Features

- Full support for Navidrome's native REST API
- Subsonic API compatibility for scrobbling, starring, and ratings
- Type-safe data models with dataclasses
- Automatic authentication and token refresh
- Retry logic with exponential backoff
- Iterator support for large result sets

## Installation

```bash
pip install navidrome-client
```

Or install from source:

```bash
git clone https://github.com/yourusername/navidrome-client.git
cd navidrome-client
pip install -e .
```

## Quick Start

```python
from navidrome_client import NavidromeClient

# Connect to Navidrome
client = NavidromeClient(
    server="http://localhost:4533",
    username="your_username",
    password="your_password"
)

# Test connection
if client.ping():
    print("Connected!")

# Get songs
songs = client.get_songs(limit=10)
for song in songs:
    print(f"{song.artist} - {song.title}")

# Search for a specific song
songs = client.get_songs(title="Bohemian Rhapsody")

# Get starred songs
starred = client.get_songs(starred=True)

# Iterate over all songs (memory-efficient)
for song in client.iter_songs():
    print(song.path)
```

## API Reference

### NavidromeClient

The main client class for interacting with Navidrome.

#### Constructor

```python
NavidromeClient(
    server: str,           # Navidrome server URL
    username: str,         # Username
    password: str,         # Password
    timeout: int = 30,     # Request timeout in seconds
    retries: int = 3,      # Number of retries for failed requests
)
```

### Songs

#### get_songs()

Get a list of songs with optional filtering.

```python
songs = client.get_songs(
    offset=0,              # Starting index
    limit=100,             # Max results
    sort="title",          # Sort field
    order="ASC",           # Sort order (ASC/DESC)
    title="search term",   # Filter by title
    artist_id="...",       # Filter by artist
    album_id="...",        # Filter by album
    genre_id="...",        # Filter by genre
    starred=True,          # Filter starred only
)
```

#### get_song()

Get a single song by ID.

```python
song = client.get_song("song_id")
print(song.title, song.duration, song.path)
```

#### iter_songs()

Iterate over all songs (memory-efficient for large libraries).

```python
for song in client.iter_songs(batch_size=500):
    process(song)
```

#### find_song_by_path()

Find a song by its file path.

```python
song = client.find_song_by_path("/music/Artist/Album/01 Track.flac")
if song:
    print(f"Found: {song.id}")
```

### Albums

#### get_albums()

Get a list of albums.

```python
albums = client.get_albums(
    offset=0,
    limit=100,
    sort="name",
    order="ASC",
    name="search term",
    artist_id="...",
    genre_id="...",
    starred=True,
    recently_played=True,
)
```

#### get_album()

Get a single album by ID.

```python
album = client.get_album("album_id")
print(album.name, album.artist, album.song_count)
```

### Artists

#### get_artists()

Get a list of artists.

```python
artists = client.get_artists(
    offset=0,
    limit=100,
    sort="name",
    order="ASC",
    name="search term",
    starred=True,
)
```

#### get_artist()

Get a single artist by ID.

```python
artist = client.get_artist("artist_id")
print(artist.name, artist.album_count, artist.song_count)
```

### Playlists

#### get_playlists()

Get all playlists.

```python
playlists = client.get_playlists()
for pl in playlists:
    print(pl.name, pl.song_count)
```

#### create_playlist()

Create a new playlist.

```python
playlist = client.create_playlist(
    name="My Playlist",
    song_ids=["id1", "id2", "id3"],
    public=False,
)
```

#### delete_playlist()

Delete a playlist.

```python
client.delete_playlist("playlist_id")
```

### User Interactions

These methods use the Subsonic API for compatibility.

#### scrobble()

Record a play for a song (increments play count).

```python
client.scrobble("song_id")

# With timestamp (Unix timestamp in seconds or milliseconds)
client.scrobble("song_id", timestamp=1699999999)

# Just update "now playing" without incrementing play count
client.scrobble("song_id", submission=False)
```

#### star() / unstar()

Star or unstar songs, albums, or artists.

```python
# Star a song
client.star(song_id="...")

# Star an album
client.star(album_id="...")

# Star an artist
client.star(artist_id="...")

# Remove star
client.unstar(song_id="...")
```

#### set_rating()

Set a rating for a song (1-5 scale, 0 to remove).

```python
client.set_rating("song_id", 5)  # 5 stars
client.set_rating("song_id", 0)  # Remove rating
```

### Streaming

#### get_stream_url()

Get a streaming URL for a song.

```python
url = client.get_stream_url("song_id")

# With transcoding options
url = client.get_stream_url(
    "song_id",
    max_bit_rate=320,  # kbps
    format="mp3",
)
```

#### get_cover_art_url()

Get cover art URL.

```python
url = client.get_cover_art_url("cover_id", size=300)
```

### Music Folders

#### get_music_folders()

Get list of configured music libraries.

```python
folders = client.get_music_folders()
for folder in folders:
    print(folder["id"], folder["name"])
```

## Data Models

### Song

```python
@dataclass
class Song:
    id: str
    title: str
    album: str
    album_id: str
    artist: str
    artist_id: str
    path: str
    duration: int          # seconds
    track_number: int
    disc_number: int
    year: Optional[int]
    genre: Optional[str]
    genres: List[str]
    size: int              # bytes
    bit_rate: int          # kbps
    sample_rate: int       # Hz
    bit_depth: int
    channels: int
    suffix: str            # file extension
    play_count: int
    play_date: Optional[datetime]
    starred: bool
    starred_at: Optional[datetime]
    rating: int            # 1-5
    # ... and more
```

### Album

```python
@dataclass
class Album:
    id: str
    name: str
    artist: str
    artist_id: str
    song_count: int
    duration: int          # seconds
    year: Optional[int]
    genre: Optional[str]
    genres: List[str]
    play_count: int
    play_date: Optional[datetime]
    starred: bool
    rating: int
    compilation: bool
    # ... and more
```

### Artist

```python
@dataclass
class Artist:
    id: str
    name: str
    album_count: int
    song_count: int
    play_count: int
    starred: bool
    rating: int
    genres: List[str]
    # ... and more
```

### Playlist

```python
@dataclass
class Playlist:
    id: str
    name: str
    owner_id: str
    owner_name: str
    song_count: int
    duration: int          # seconds
    public: bool
    comment: Optional[str]
    # ... and more
```

## Exception Handling

```python
from navidrome_client import (
    NavidromeClient,
    NavidromeError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ServerError,
)

try:
    client = NavidromeClient(server, user, password)
    song = client.get_song("invalid_id")
except AuthenticationError:
    print("Invalid credentials")
except NotFoundError:
    print("Song not found")
except RateLimitError:
    print("Too many requests, slow down")
except ServerError:
    print("Server error, try again later")
except NavidromeError as e:
    print(f"General error: {e}")
```

## License

MIT License
