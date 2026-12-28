from payloads import MATCH
from riot_experiment.models import Match, Participant
from riot_experiment.transform import ChampionStats, player_performances, stats_by_champion


def performance(champion_name: str, *, win: bool, deaths: int = 2) -> Participant:
    return Participant(
        puuid="player-1", champion_name=champion_name, kills=3, deaths=deaths, assists=5, win=win
    )


def test_player_performances_skips_matches_without_the_player() -> None:
    match = Match.model_validate(MATCH)
    assert [p.champion_name for p in player_performances([match], "player-1")] == ["Ahri"]
    assert player_performances([match], "someone-else") == []


def test_stats_by_champion_aggregates_and_sorts_by_games() -> None:
    stats = stats_by_champion(
        [
            performance("Ahri", win=True),
            performance("Lux", win=True),
            performance("Lux", win=False),
        ]
    )
    assert stats == [
        ChampionStats("Lux", games=2, wins=1, kills=6, deaths=4, assists=10),
        ChampionStats("Ahri", games=1, wins=1, kills=3, deaths=2, assists=5),
    ]
    assert stats[0].win_rate == 0.5
    assert stats[0].kda == 4.0


def test_kda_without_deaths() -> None:
    [stats] = stats_by_champion([performance("Ahri", win=True, deaths=0)])
    assert stats.kda == 8.0
