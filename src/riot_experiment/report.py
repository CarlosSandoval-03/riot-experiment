"""Steps that turn results into terminal output."""

from collections.abc import Iterable

from riot_experiment.models import LeagueEntry, Match
from riot_experiment.transform import ChampionStats


def print_section(title: str, lines: Iterable[str], *, empty: str = "None") -> None:
    print(title)
    for line in list(lines) or [empty]:
        print(f"  {line}")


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


def format_champion_stats(stats: ChampionStats) -> str:
    return (
        f"{stats.champion_name}: {stats.games} games, "
        f"{stats.win_rate:.0%} win rate, {stats.kda:.2f} KDA"
    )
