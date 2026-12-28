"""Steps that fetch data. Single requests live in RiotClient; these combine several."""

from riot_experiment.client import RiotClient
from riot_experiment.models import Match


def recent_matches(client: RiotClient, puuid: str, count: int) -> list[Match]:
    return [client.get_match(match_id) for match_id in client.get_match_ids(puuid, count=count)]
