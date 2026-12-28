from payloads import MATCH
from riot_experiment.models import LeagueEntry, Match
from riot_experiment.report import format_league_entry, format_match


def test_format_league_entry_without_tier() -> None:
    entry = LeagueEntry(queue_type="CHERRY", league_points=0, wins=1, losses=2)
    assert format_league_entry(entry) == "CHERRY: no tier, 0 LP, 1W 2L"


def test_format_match_without_the_player() -> None:
    assert format_match(Match.model_validate(MATCH), "other") == "LA1_1  CLASSIC  31:05"
