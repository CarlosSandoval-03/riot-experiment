import argparse
import logging
import sys
from collections.abc import Sequence

import httpx

from riot_experiment.client import MAX_MATCH_COUNT, RiotClient
from riot_experiment.config import load_api_key
from riot_experiment.errors import RiotError
from riot_experiment.models import LeagueEntry, Match
from riot_experiment.routing import Platform


def parse_riot_id(value: str) -> tuple[str, str]:
    game_name, separator, tag_line = value.rpartition("#")
    if not (separator and game_name and tag_line):
        raise argparse.ArgumentTypeError(f"expected NAME#TAG, got {value!r}")
    return game_name, tag_line


def parse_match_count(value: str) -> int:
    count = int(value)
    if not 0 <= count <= MAX_MATCH_COUNT:
        raise argparse.ArgumentTypeError(f"must be between 0 and {MAX_MATCH_COUNT}")
    return count


def format_league_entry(entry: LeagueEntry) -> str:
    division = " ".join(part for part in (entry.tier, entry.rank) if part) or "no tier"
    return (
        f"{entry.queue_type}: {division}, {entry.league_points} LP, {entry.wins}W {entry.losses}L"
    )


def format_match(match: Match, puuid: str) -> str:
    minutes, seconds = divmod(match.info.duration_seconds, 60)
    summary = f"{match.metadata.match_id}  {match.info.game_mode}  {minutes}:{seconds:02d}"
    player = match.participant(puuid)
    if player is None:
        return summary
    result = "win" if player.win else "loss"
    score = f"{player.kills}/{player.deaths}/{player.assists}"
    return f"{summary}  {player.champion_name}  {score}  {result}"


def print_player_summary(client: RiotClient, game_name: str, tag_line: str, count: int) -> None:
    account = client.get_account(game_name, tag_line)
    print(f"{account.game_name or game_name}#{account.tag_line or tag_line}")

    print("\nRanked")
    entries = client.get_league_entries(account.puuid)
    for entry in entries:
        print(f"  {format_league_entry(entry)}")
    if not entries:
        print("  Unranked")

    print("\nRecent matches")
    match_ids = client.get_match_ids(account.puuid, count=count)
    for match_id in match_ids:
        print(f"  {format_match(client.get_match(match_id), account.puuid)}")
    if not match_ids:
        print("  None")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="riot-experiment", description="Show the rank and recent matches of a player."
    )
    parser.add_argument("riot_id", type=parse_riot_id, metavar="NAME#TAG")
    parser.add_argument(
        "--platform",
        type=Platform,
        choices=list(Platform),
        default=Platform.LA1,
        help="server the player uses (default: %(default)s)",
    )
    parser.add_argument(
        "--matches",
        type=parse_match_count,
        default=5,
        help=f"matches to show, up to {MAX_MATCH_COUNT} (default: %(default)s)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    game_name, tag_line = args.riot_id
    try:
        with RiotClient(load_api_key(), args.platform) as client:
            print_player_summary(client, game_name, tag_line, args.matches)
    except (RiotError, httpx.HTTPError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0
