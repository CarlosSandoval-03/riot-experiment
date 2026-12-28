"""Analysis pipelines. Each one chains steps from extract, transform and report."""

from collections.abc import Sequence

from riot_experiment import extract, report, transform
from riot_experiment.cli import Pipeline, PlayerQuery, run
from riot_experiment.client import RiotClient


def player_summary(client: RiotClient, query: PlayerQuery) -> None:
    """Show the rank and recent matches of a player."""
    account = client.get_account(query.game_name, query.tag_line)
    entries = client.get_league_entries(account.puuid)
    matches = extract.recent_matches(client, account.puuid, query.match_count)

    report.print_section("Ranked", map(report.format_league_entry, entries), empty="Unranked")
    report.print_section(
        "Recent matches", (report.format_match(match, account.puuid) for match in matches)
    )


def champion_performance(client: RiotClient, query: PlayerQuery) -> None:
    """Show win rate and KDA per champion over recent matches."""
    account = client.get_account(query.game_name, query.tag_line)
    matches = extract.recent_matches(client, account.puuid, query.match_count)
    performances = transform.player_performances(matches, account.puuid)
    stats = transform.stats_by_champion(performances)

    report.print_section("Champions", map(report.format_champion_stats, stats))


PIPELINES: dict[str, Pipeline] = {
    "player-summary": player_summary,
    "champion-performance": champion_performance,
}


def main(argv: Sequence[str] | None = None) -> int:
    return run(PIPELINES, argv)
