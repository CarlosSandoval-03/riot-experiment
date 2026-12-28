import logging
import time
from collections.abc import Callable
from http import HTTPStatus
from types import TracebackType
from typing import Self
from urllib.parse import quote

import httpx
from pydantic import TypeAdapter

from riot_experiment.errors import ApiError, AuthenticationError, NotFoundError, RateLimitError
from riot_experiment.models import Account, LeagueEntry, Match
from riot_experiment.routing import Platform, Region

MAX_MATCH_COUNT = 100

logger = logging.getLogger(__name__)

_match_ids = TypeAdapter(list[str])
_league_entries = TypeAdapter(list[LeagueEntry])


class RiotClient:
    """Synchronous client for the League of Legends endpoints used in this project."""

    def __init__(
        self,
        api_key: str,
        platform: Platform,
        *,
        max_retries: int = 2,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._platform = platform
        self._max_retries = max_retries
        self._sleep = sleep
        self._http = httpx.Client(
            headers={"X-Riot-Token": api_key}, timeout=10.0, transport=transport
        )

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()

    def get_account(self, game_name: str, tag_line: str) -> Account:
        path = (
            "/riot/account/v1/accounts/by-riot-id/"
            f"{quote(game_name, safe='')}/{quote(tag_line, safe='')}"
        )
        response = self._get(self._platform.account_region, path)
        return Account.model_validate_json(response.content)

    def get_league_entries(self, puuid: str) -> list[LeagueEntry]:
        response = self._get(self._platform, f"/lol/league/v4/entries/by-puuid/{puuid}")
        return _league_entries.validate_json(response.content)

    def get_match_ids(self, puuid: str, *, start: int = 0, count: int = 20) -> list[str]:
        """Return match IDs, most recent first."""
        if not 0 <= count <= MAX_MATCH_COUNT:
            raise ValueError(f"count must be between 0 and {MAX_MATCH_COUNT}, got {count}")
        response = self._get(
            self._platform.region,
            f"/lol/match/v5/matches/by-puuid/{puuid}/ids",
            params={"start": start, "count": count},
        )
        return _match_ids.validate_json(response.content)

    def get_match(self, match_id: str) -> Match:
        response = self._get(self._platform.region, f"/lol/match/v5/matches/{match_id}")
        return Match.model_validate_json(response.content)

    def _get(
        self, host: Platform | Region, path: str, params: dict[str, int] | None = None
    ) -> httpx.Response:
        url = f"https://{host}.api.riotgames.com{path}"
        response = self._http.get(url, params=params)
        for _ in range(self._max_retries):
            # Riot omits Retry-After when the limit comes from an underlying service.
            retry_after = response.headers.get("Retry-After")
            if response.status_code != HTTPStatus.TOO_MANY_REQUESTS or retry_after is None:
                break
            logger.warning("Rate limited, retrying in %s seconds", retry_after)
            self._sleep(float(retry_after))
            response = self._http.get(url, params=params)
        _raise_for_status(response)
        return response


def _raise_for_status(response: httpx.Response) -> None:
    if response.is_success:
        return
    error_type: type[ApiError]
    match response.status_code:
        case HTTPStatus.UNAUTHORIZED | HTTPStatus.FORBIDDEN:
            error_type = AuthenticationError
        case HTTPStatus.NOT_FOUND:
            error_type = NotFoundError
        case HTTPStatus.TOO_MANY_REQUESTS:
            error_type = RateLimitError
        case _:
            error_type = ApiError
    raise error_type(response.status_code, response.reason_phrase)
