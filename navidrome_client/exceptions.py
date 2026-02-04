"""
Custom exceptions for Navidrome client.
"""


class NavidromeError(Exception):
    """Base exception for Navidrome client errors."""

    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response = response


class AuthenticationError(NavidromeError):
    """Raised when authentication fails."""
    pass


class NotFoundError(NavidromeError):
    """Raised when a requested resource is not found."""
    pass


class RateLimitError(NavidromeError):
    """Raised when rate limit is exceeded."""
    pass


class ServerError(NavidromeError):
    """Raised when the server returns a 5xx error."""
    pass
