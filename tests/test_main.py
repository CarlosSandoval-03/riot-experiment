import httpx
import pytest

from payloads import ACCOUNT, LEAGUE_ENTRY, MATCH
from riot_experiment.cli import PlayerQuery
from riot_experiment.client import RiotClient
from riot_experiment.main import champion_performance, main, player_summary
from riot_experiment.routing import Platform

QUERY = PlayerQuery("some player", "lan", match_count=1)


def client_with(*payloads: object) -> RiotClient:
    responses = iter([httpx.Response(200, json=payload) for payload in payloads])
    return RiotClient(
        "test-key", Platform.LA1, transport=httpx.MockTransport(lambda _: next(responses))
    )


def test_player_summary(capsys: pytest.CaptureFixture[str]) -> None:
    with client_with(ACCOUNT, [LEAGUE_ENTRY], ["LA1_1"], MATCH) as client:
        player_summary(client, QUERY)

    assert capsys.readouterr().out.splitlines() == [
        "Ranked",
        "  RANKED_SOLO_5x5: GOLD II, 40 LP, 12W 10L",
        "Recent matches",
        "  LA1_1  CLASSIC  31:05  Ahri  7/2/9  win",
    ]


def test_player_summary_without_ranked_or_matches(capsys: pytest.CaptureFixture[str]) -> None:
    with client_with(ACCOUNT, [], []) as client:
        player_summary(client, QUERY)

    assert capsys.readouterr().out.splitlines() == [
        "Ranked",
        "  Unranked",
        "Recent matches",
        "  None",
    ]


def test_champion_performance(capsys: pytest.CaptureFixture[str]) -> None:
    with client_with(ACCOUNT, ["LA1_1"], MATCH) as client:
        champion_performance(client, QUERY)

    assert capsys.readouterr().out.splitlines() == [
        "Champions",
        "  Ahri: 1 games, 100% win rate, 8.00 KDA",
    ]


def test_missing_key_is_reported_without_a_traceback(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("RIOT_API_KEY", "")
    assert main(["player-summary", "Some Player#LAN"]) == 1
    assert "RIOT_API_KEY is not set" in capsys.readouterr().err
