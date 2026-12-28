class RiotError(Exception):
    """Base class for every error this package raises on purpose."""


class ConfigError(RiotError):
    """The local configuration is missing or invalid."""


class ApiError(RiotError):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(f"Riot API returned {status_code}: {message}")
        self.status_code = status_code


class AuthenticationError(ApiError):
    """The API key was missing, expired or rejected."""


class NotFoundError(ApiError):
    """The requested resource does not exist."""


class RateLimitError(ApiError):
    """The rate limit was still exceeded after the allowed retries."""
