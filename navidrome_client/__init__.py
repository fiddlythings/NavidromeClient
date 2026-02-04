"""
Navidrome Client Library

A Python client for interacting with Navidrome's native REST API and Subsonic API.
"""

from .client import NavidromeClient
from .models import Song, Album, Artist, Playlist, User
from .exceptions import (
    NavidromeError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ServerError,
)

__version__ = "0.1.0"
__all__ = [
    "NavidromeClient",
    "Song",
    "Album",
    "Artist",
    "Playlist",
    "User",
    "NavidromeError",
    "AuthenticationError",
    "NotFoundError",
    "RateLimitError",
    "ServerError",
]
