"""Steps that compute results from data already in memory. No requests and no printing."""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from riot_experiment.models import Match, Participant


@dataclass(frozen=True)
class ChampionStats:
    champion_name: str
    games: int
    wins: int
    kills: int
    deaths: int
    assists: int

    @property
    def win_rate(self) -> float:
        return self.wins / self.games

    @property
    def kda(self) -> float:
        # A deathless record counts as one death, the usual convention for KDA.
        return (self.kills + self.assists) / max(self.deaths, 1)


def player_performances(matches: Iterable[Match], puuid: str) -> list[Participant]:
    performances = (match.participant(puuid) for match in matches)
    return [performance for performance in performances if performance is not None]


def stats_by_champion(performances: Iterable[Participant]) -> list[ChampionStats]:
    """Aggregate performances per champion, most played first."""
    by_champion: defaultdict[str, list[Participant]] = defaultdict(list)
    for performance in performances:
        by_champion[performance.champion_name].append(performance)

    stats = [
        ChampionStats(
            champion_name=champion_name,
            games=len(games),
            wins=sum(game.win for game in games),
            kills=sum(game.kills for game in games),
            deaths=sum(game.deaths for game in games),
            assists=sum(game.assists for game in games),
        )
        for champion_name, games in by_champion.items()
    ]
    return sorted(stats, key=lambda champion: champion.games, reverse=True)
