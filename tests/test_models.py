from payloads import MATCH
from riot_experiment.models import Match, MatchInfo


def test_participant_is_found_by_puuid() -> None:
    match = Match.model_validate(MATCH)
    player = match.participant("player-1")
    assert player is not None
    assert player.champion_name == "Ahri"
    assert match.participant("someone-else") is None


def test_duration_is_in_seconds_when_end_timestamp_is_present() -> None:
    info = MatchInfo(game_mode="CLASSIC", game_duration=1865, game_end_timestamp=1, participants=[])
    assert info.duration_seconds == 1865


def test_duration_is_converted_from_milliseconds_in_old_matches() -> None:
    info = MatchInfo(game_mode="CLASSIC", game_duration=1_865_000, participants=[])
    assert info.duration_seconds == 1865
