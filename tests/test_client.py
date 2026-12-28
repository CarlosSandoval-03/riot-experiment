import httpx
import pytest

from payloads import ACCOUNT, LEAGUE_ENTRY, MATCH
from riot_experiment.client import RiotClient
from riot_experiment.errors import ApiError, AuthenticationError, NotFoundError, RateLimitError
from riot_experiment.routing import Platform


class FakeApi:
    """Returns queued responses in order and records what the client did."""

    def __init__(self, *responses: httpx.Response) -> None:
        self._responses = list(responses)
        self.requests: list[httpx.Request] = []
        self.sleeps: list[float] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self._responses.pop(0)

    def client(self, platform: Platform = Platform.LA1) -> RiotClient:
        return RiotClient(
            "test-key",
            platform,
            transport=httpx.MockTransport(self.handle),
            sleep=self.sleeps.append,
        )


def rate_limited() -> httpx.Response:
    return httpx.Response(429, headers={"Retry-After": "3"})


def test_get_account_escapes_the_riot_id_and_sends_the_key() -> None:
    api = FakeApi(httpx.Response(200, json=ACCOUNT))
    with api.client() as client:
        account = client.get_account("Some/Player ñ", "LAN")

    assert account.puuid == "player-1"
    request = api.requests[0]
    assert request.headers["X-Riot-Token"] == "test-key"
    assert str(request.url) == (
        "https://americas.api.riotgames.com"
        "/riot/account/v1/accounts/by-riot-id/Some%2FPlayer%20%C3%B1/LAN"
    )


def test_get_league_entries_uses_the_platform_host() -> None:
    api = FakeApi(httpx.Response(200, json=[LEAGUE_ENTRY]))
    with api.client() as client:
        entries = client.get_league_entries("player-1")

    assert entries[0].tier == "GOLD"
    assert str(api.requests[0].url) == (
        "https://la1.api.riotgames.com/lol/league/v4/entries/by-puuid/player-1"
    )


def test_get_match_ids_sends_pagination_to_the_match_region() -> None:
    api = FakeApi(httpx.Response(200, json=["OC1_1", "OC1_2"]))
    with api.client(Platform.OC1) as client:
        assert client.get_match_ids("player-1", start=10, count=2) == ["OC1_1", "OC1_2"]

    url = api.requests[0].url
    assert url.host == "sea.api.riotgames.com"
    assert url.path == "/lol/match/v5/matches/by-puuid/player-1/ids"
    assert dict(url.params) == {"start": "10", "count": "2"}


@pytest.mark.parametrize("count", [-1, 101])
def test_get_match_ids_rejects_an_invalid_count(count: int) -> None:
    api = FakeApi()
    with api.client() as client, pytest.raises(ValueError, match="between 0 and 100"):
        client.get_match_ids("player-1", count=count)
    assert api.requests == []


def test_get_match() -> None:
    api = FakeApi(httpx.Response(200, json=MATCH))
    with api.client() as client:
        match = client.get_match("LA1_1")

    assert match.metadata.match_id == "LA1_1"
    assert api.requests[0].url.path == "/lol/match/v5/matches/LA1_1"


@pytest.mark.parametrize(
    ("status_code", "error_type"),
    [
        (401, AuthenticationError),
        (403, AuthenticationError),
        (404, NotFoundError),
        (503, ApiError),
    ],
)
def test_error_responses_are_mapped(status_code: int, error_type: type[ApiError]) -> None:
    api = FakeApi(httpx.Response(status_code))
    with api.client() as client, pytest.raises(error_type) as caught:
        client.get_match("LA1_1")
    assert caught.value.status_code == status_code
    assert len(api.requests) == 1


def test_waits_for_retry_after_and_tries_again() -> None:
    api = FakeApi(rate_limited(), httpx.Response(200, json=MATCH))
    with api.client() as client:
        client.get_match("LA1_1")
    assert api.sleeps == [3.0]


def test_gives_up_after_the_allowed_retries() -> None:
    api = FakeApi(rate_limited(), rate_limited(), rate_limited())
    with api.client() as client, pytest.raises(RateLimitError):
        client.get_match("LA1_1")
    assert api.sleeps == [3.0, 3.0]


def test_does_not_retry_without_retry_after() -> None:
    api = FakeApi(httpx.Response(429))
    with api.client() as client, pytest.raises(RateLimitError):
        client.get_match("LA1_1")
    assert api.sleeps == []
