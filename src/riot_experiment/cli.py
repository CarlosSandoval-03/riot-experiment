import argparse
import logging
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

import httpx

from riot_experiment.client import MAX_MATCH_COUNT, RiotClient
from riot_experiment.config import load_api_key
from riot_experiment.errors import RiotError
from riot_experiment.routing import Platform


@dataclass(frozen=True)
class PlayerQuery:
    game_name: str
    tag_line: str
    match_count: int


type Pipeline = Callable[[RiotClient, PlayerQuery], None]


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


def build_parser(pipelines: Mapping[str, Pipeline]) -> argparse.ArgumentParser:
    """Create one subcommand per pipeline, described by the pipeline's docstring."""
    options = argparse.ArgumentParser(add_help=False)
    options.add_argument("riot_id", type=parse_riot_id, metavar="NAME#TAG")
    options.add_argument(
        "--platform",
        type=Platform,
        choices=list(Platform),
        default=Platform.LA1,
        help="server the player uses (default: %(default)s)",
    )
    options.add_argument(
        "--matches",
        type=parse_match_count,
        default=5,
        help=f"matches to analyze, up to {MAX_MATCH_COUNT} (default: %(default)s)",
    )

    parser = argparse.ArgumentParser(prog="riot-experiment")
    commands = parser.add_subparsers(dest="pipeline", required=True, metavar="PIPELINE")
    for name, pipeline in pipelines.items():
        commands.add_parser(
            name, parents=[options], help=pipeline.__doc__, description=pipeline.__doc__
        )
    return parser


def run(pipelines: Mapping[str, Pipeline], argv: Sequence[str] | None = None) -> int:
    """Run the pipeline chosen on the command line and return the exit code."""
    args = build_parser(pipelines).parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    game_name, tag_line = args.riot_id
    query = PlayerQuery(game_name, tag_line, args.matches)
    try:
        with RiotClient(load_api_key(), args.platform) as client:
            pipelines[args.pipeline](client, query)
    except (RiotError, httpx.HTTPError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0
