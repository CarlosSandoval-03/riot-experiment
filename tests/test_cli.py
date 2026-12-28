import argparse

import pytest

from riot_experiment.cli import PlayerQuery, build_parser, parse_riot_id, run
from riot_experiment.client import RiotClient


def test_parse_riot_id() -> None:
    assert parse_riot_id("Some Player#LAN") == ("Some Player", "LAN")


@pytest.mark.parametrize("value", ["", "name", "name#", "#tag"])
def test_parse_riot_id_rejects_incomplete_ids(value: str) -> None:
    with pytest.raises(argparse.ArgumentTypeError):
        parse_riot_id(value)


def test_run_calls_only_the_chosen_pipeline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RIOT_API_KEY", "test-key")
    calls: list[tuple[str, PlayerQuery]] = []

    def first(client: RiotClient, query: PlayerQuery) -> None:
        calls.append(("first", query))

    def second(client: RiotClient, query: PlayerQuery) -> None:
        calls.append(("second", query))

    pipelines = {"first": first, "second": second}
    assert run(pipelines, ["second", "Some Player#LAN", "--matches=3"]) == 0
    assert calls == [("second", PlayerQuery("Some Player", "LAN", 3))]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["unknown", "Some Player#LAN"],
        ["known", "Some Player#LAN", "--matches=-1"],
        ["known", "Some Player#LAN", "--matches=101"],
        ["known", "Some Player#LAN", "--matches=many"],
    ],
)
def test_invalid_arguments_exit(arguments: list[str]) -> None:
    def known(client: RiotClient, query: PlayerQuery) -> None:
        raise AssertionError("should not run")

    with pytest.raises(SystemExit):
        build_parser({"known": known}).parse_args(arguments)
