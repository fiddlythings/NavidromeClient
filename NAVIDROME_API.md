# Navidrome API Documentation

This document describes the Navidrome music server API, covering both the native REST API and the Subsonic-compatible API.

## Overview

Navidrome exposes two APIs:

1. **Native REST API** (`/api/`) - Modern REST interface with JWT authentication
2. **Subsonic API** (`/rest/`) - Compatible with Subsonic clients, uses token-based auth

## Authentication

### Native REST API

The native API uses JWT (JSON Web Token) authentication.

#### Login

```
POST /auth/login
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

**Response:**
```json
{
    "id": "user_id",
    "isAdmin": false,
    "name": "Display Name",
    "username": "your_username",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "subsonicSalt": "abc123",
    "subsonicToken": "md5_hash_for_subsonic"
}
```

#### Using the Token

Include the JWT token in requests via header:

```
X-ND-Authorization: Bearer <token>
```

**Token Lifecycle:**
- Tokens expire after 48 hours (default)
- Tokens are automatically refreshed on each request
- New token returned in `X-ND-Authorization` response header

#### Rate Limiting

Login endpoint is rate-limited: 5 attempts per minute.

### Subsonic API

The Subsonic API uses salted password hashing.

**Required Parameters:**
- `u` - Username
- `t` - Authentication token: `md5(password + salt)` in lowercase hex
- `s` - Random salt string (minimum 6 characters)
- `v` - API version (e.g., "1.16.1")
- `c` - Client identifier
- `f` - Response format: "json" or "xml"

**Example:**
```
GET /rest/ping?u=demo&t=26719a1196d2a940&s=c19b2d&v=1.16.1&c=myapp&f=json
```

---

## Native REST API Endpoints

### Common Parameters

All list endpoints support:
- `_start` (int): Starting index (default: 0)
- `_end` (int): Ending index (exclusive)
- `_sort` (string): Field to sort by
- `_order` (string): "ASC" or "DESC"

### Songs

#### List Songs

```
GET /api/song
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `_start` | int | Starting index |
| `_end` | int | Ending index |
| `_sort` | string | Sort field: `title`, `artist`, `album`, `random`, `created_at`, `recently_added`, `starred_at` |
| `_order` | string | `ASC` or `DESC` |
| `title` | string | Full-text search in titles |
| `album_id` | string | Filter by album |
| `artist_id` | string | Filter by artist |
| `genre_id` | string | Filter by genre |
| `starred` | boolean | Filter starred songs |
| `library_id` | int | Filter by library |

**Response Fields:**
```json
{
    "id": "string",
    "title": "string",
    "album": "string",
    "albumId": "string",
    "artist": "string",
    "artistId": "string",
    "path": "string",           // File system path (relative to music folder)
    "duration": 0,              // Seconds
    "trackNumber": 0,
    "discNumber": 1,
    "year": 2024,
    "genre": "string",
    "genres": [{"name": "Rock"}],
    "size": 0,                  // Bytes
    "bitRate": 320,             // kbps
    "sampleRate": 44100,        // Hz
    "bitDepth": 16,
    "channels": 2,
    "suffix": "flac",           // File extension
    "playCount": 0,
    "playDate": "2024-01-01T00:00:00Z",
    "starred": false,
    "starredAt": "2024-01-01T00:00:00Z",
    "rating": 0,                // 1-5, 0 = not rated
    "comment": "string",
    "lyrics": "string",
    "musicBrainzId": "uuid",
    "hasCoverArt": true,
    "compilation": false,
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
    "albumArtist": "string",
    "albumArtistId": "string",
    "rgTrackGain": 0.0,         // ReplayGain
    "rgTrackPeak": 0.0,
    "rgAlbumGain": 0.0,
    "rgAlbumPeak": 0.0
}
```

#### Get Single Song

```
GET /api/song/{id}
```

#### Get Song's Playlists

```
GET /api/song/{id}/playlists
```

Returns all playlists containing this song.

### Albums

#### List Albums

```
GET /api/album
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Filter by album name |
| `artist_id` | string | Filter by artist |
| `genre_id` | string | Filter by genre |
| `starred` | boolean | Filter starred albums |
| `recently_played` | boolean | Filter recently played |
| `has_rating` | boolean | Filter albums with ratings |

**Response Fields:**
```json
{
    "id": "string",
    "name": "string",
    "artist": "string",
    "artistId": "string",
    "albumArtist": "string",
    "albumArtistId": "string",
    "songCount": 0,
    "duration": 0,              // Total duration in seconds
    "year": 2024,
    "minYear": 2024,
    "maxYear": 2024,
    "genre": "string",
    "genres": [{"name": "Rock"}],
    "playCount": 0,
    "playDate": "2024-01-01T00:00:00Z",
    "starred": false,
    "starredAt": "2024-01-01T00:00:00Z",
    "rating": 0,
    "compilation": false,
    "paths": ["path/to/album"],
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z"
}
```

#### Get Single Album

```
GET /api/album/{id}
```

### Artists

#### List Artists

```
GET /api/artist
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Filter by name |
| `starred` | boolean | Filter starred artists |

**Response Fields:**
```json
{
    "id": "string",
    "name": "string",
    "sortName": "string",
    "albumCount": 0,
    "songCount": 0,
    "playCount": 0,
    "starred": false,
    "starredAt": "2024-01-01T00:00:00Z",
    "rating": 0,
    "musicBrainzId": "uuid",
    "genres": [{"name": "Rock"}]
}
```

#### Get Single Artist

```
GET /api/artist/{id}
```

### Playlists

#### List Playlists

```
GET /api/playlist
```

**Response Fields:**
```json
{
    "id": "string",
    "name": "string",
    "ownerId": "string",
    "ownerName": "string",
    "songCount": 0,
    "duration": 0,              // Total duration in seconds
    "public": false,
    "comment": "string",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
    "rules": {}                 // For smart playlists
}
```

#### Get Single Playlist

```
GET /api/playlist/{id}
```

#### Create Playlist

```
POST /api/playlist
Content-Type: application/json

{
    "name": "My Playlist",
    "songs": ["song_id_1", "song_id_2"],
    "public": false
}
```

#### Update Playlist

```
PUT /api/playlist/{id}
Content-Type: application/json

{
    "name": "Updated Name",
    "songs": ["song_id_1", "song_id_2", "song_id_3"],
    "public": true
}
```

#### Delete Playlist

```
DELETE /api/playlist/{id}
```

### Users

#### List Users (Admin only)

```
GET /api/user
```

#### Get Current User

```
GET /api/user/current
```

---

## Subsonic API Endpoints

The Subsonic API is used for compatibility with Subsonic clients and for certain operations not available in the native API.

### System

#### Ping

```
GET /rest/ping
```

Test connectivity. Returns empty response on success.

#### Get Music Folders

```
GET /rest/getMusicFolders
```

**Response:**
```json
{
    "subsonic-response": {
        "status": "ok",
        "musicFolders": {
            "musicFolder": [
                {"id": 1, "name": "Music Library"},
                {"id": 2, "name": "Podcasts"}
            ]
        }
    }
}
```

### Media Annotation

#### Scrobble

```
GET /rest/scrobble
```

Register a song play (updates play count and "now playing").

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | **Required.** Song ID |
| `time` | long | Timestamp in milliseconds since epoch |
| `submission` | boolean | `true` = increment play count (default), `false` = just update "now playing" |

#### Star

```
GET /rest/star
```

Add star to songs, albums, or artists.

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | Song ID(s) to star (can specify multiple) |
| `albumId` | string | Album ID(s) to star |
| `artistId` | string | Artist ID(s) to star |

#### Unstar

```
GET /rest/unstar
```

Remove star from songs, albums, or artists. Same parameters as `star`.

#### Set Rating

```
GET /rest/setRating
```

Set a rating for a song.

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | **Required.** Song ID |
| `rating` | int | **Required.** Rating value: 1-5, or 0 to remove |

### Streaming

#### Stream

```
GET /rest/stream
```

Stream a song.

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | **Required.** Song ID |
| `maxBitRate` | int | Maximum bitrate in kbps (for transcoding) |
| `format` | string | Target format: `mp3`, `opus`, `ogg`, `raw` |
| `timeOffset` | int | Start streaming at this offset (seconds) |
| `estimateContentLength` | boolean | Estimate content length for seeking |

#### Download

```
GET /rest/download
```

Download a song file. Same parameters as `stream`.

#### Get Cover Art

```
GET /rest/getCoverArt
```

Get album/song cover art.

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | **Required.** Cover art ID |
| `size` | int | Image size in pixels (square) |

### Search

#### Search (v3)

```
GET /rest/search3
```

Search for songs, albums, and artists.

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | string | Search query |
| `artistCount` | int | Max artists to return |
| `artistOffset` | int | Artist result offset |
| `albumCount` | int | Max albums to return |
| `albumOffset` | int | Album result offset |
| `songCount` | int | Max songs to return |
| `songOffset` | int | Song result offset |
| `musicFolderId` | int | Filter by music folder |

---

## Error Handling

### Native API Errors

HTTP status codes:
- `200` - Success
- `400` - Bad request
- `401` - Unauthorized (invalid or expired token)
- `404` - Resource not found
- `429` - Rate limit exceeded
- `500` - Server error

### Subsonic API Errors

Subsonic errors are returned in the response body:

```json
{
    "subsonic-response": {
        "status": "failed",
        "error": {
            "code": 40,
            "message": "Wrong username or password"
        }
    }
}
```

**Error Codes:**
| Code | Description |
|------|-------------|
| 0 | Generic error |
| 10 | Required parameter missing |
| 20 | Incompatible Subsonic REST protocol version |
| 30 | Incompatible Subsonic REST protocol version (client too old) |
| 40 | Wrong username or password |
| 41 | Token authentication not supported |
| 50 | User not authorized for operation |
| 60 | Trial expired |
| 70 | Data not found |

---

## Path Handling

### Native API

The native API returns file paths relative to the music folder root:

```
Artist/Album/01 - Track.flac
```

### File Path Matching

When matching files between systems:
1. Navidrome stores paths relative to the music folder
2. To match with absolute paths, prepend `/music/` (or your music folder path)
3. Paths are case-sensitive on Linux, case-insensitive on macOS/Windows

---

## Rate Limiting

- Login: 5 attempts per minute
- General API: No documented hard limits, but be respectful
- Recommended: Add small delays (50-100ms) between bulk operations

---

## Pagination

All list endpoints support pagination:

```
GET /api/song?_start=0&_end=100    # First 100 songs
GET /api/song?_start=100&_end=200  # Next 100 songs
```

The response includes total count in the `X-Total-Count` header (native API).

---

## Best Practices

1. **Use JWT tokens** - They're automatically refreshed and more secure
2. **Handle token expiry** - Re-authenticate on 401 responses
3. **Implement retries** - Use exponential backoff for 5xx errors
4. **Paginate large requests** - Don't request all songs at once
5. **Use native API when possible** - It returns more accurate data (especially paths)
6. **Use Subsonic API for scrobbling** - The native API doesn't have scrobble endpoints

---

## Version Compatibility

- Native API: Introduced in Navidrome 0.40+
- Subsonic API: Compatible with Subsonic API version 1.16.1

Always check your Navidrome version for feature availability.
