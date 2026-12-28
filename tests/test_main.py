import argparse

import httpx
import pytest

from payloads import ACCOUNT, LEAGUE_ENTRY, MATCH
from riot_experiment import main as cli
from riot_experiment.client import RiotClient
from riot_experiment.models import LeagueEntry, Match
from riot_experiment.routing import Platform


def client_with(*payloads: object) -> RiotClient:
    responses = iter([httpx.Response(200, json=payload) for payload in payloads])
    return RiotClient(
        "test-key", Platform.LA1, transport=httpx.MockTransport(lambda _: next(responses))
    )


def test_parse_riot_id() -> None:
    assert cli.parse_riot_id("Some Player#LAN") == ("Some Player", "LAN")


@pytest.mark.parametrize("value", ["", "name", "name#", "#tag"])
def test_parse_riot_id_rejects_incomplete_ids(value: str) -> None:
    with pytest.raises(argparse.ArgumentTypeError):
        cli.parse_riot_id(value)


@pytest.mark.parametrize("value", ["-1", "101", "many"])
def test_invalid_match_count_exits(value: str) -> None:
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["Some Player#LAN", f"--matches={value}"])


def test_format_league_entry_without_tier() -> None:
    entry = LeagueEntry(queue_type="CHERRY", league_points=0, wins=1, losses=2)
    assert cli.format_league_entry(entry) == "CHERRY: no tier, 0 LP, 1W 2L"


def test_format_match_without_the_player() -> None:
    assert cli.format_match(Match.model_validate(MATCH), "other") == "LA1_1  CLASSIC  31:05"


def test_player_summary(capsys: pytest.CaptureFixture[str]) -> None:
    with client_with(ACCOUNT, [LEAGUE_ENTRY], ["LA1_1"], MATCH) as client:
        cli.print_player_summary(client, "some player", "lan", 1)

    assert capsys.readouterr().out.splitlines() == [
        "Some Player#LAN",
        "",
        "Ranked",
        "  RANKED_SOLO_5x5: GOLD II, 40 LP, 12W 10L",
        "",
        "Recent matches",
        "  LA1_1  CLASSIC  31:05  Ahri  7/2/9  win",
    ]


def test_player_summary_without_ranked_or_matches(capsys: pytest.CaptureFixture[str]) -> None:
    with client_with(ACCOUNT, [], []) as client:
        cli.print_player_summary(client, "some player", "lan", 1)

    output = capsys.readouterr().out
    assert "Unranked" in output
    assert "None" in output


def test_missing_key_is_reported_without_a_traceback(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("RIOT_API_KEY", "")
    assert cli.main(["Some Player#LAN"]) == 1
    assert "RIOT_API_KEY is not set" in capsys.readouterr().err
