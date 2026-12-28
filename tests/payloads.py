"""Trimmed Riot API responses."""

ACCOUNT: dict[str, object] = {"puuid": "player-1", "gameName": "Some Player", "tagLine": "LAN"}

LEAGUE_ENTRY: dict[str, object] = {
    "leagueId": "league-1",
    "queueType": "RANKED_SOLO_5x5",
    "tier": "GOLD",
    "rank": "II",
    "leaguePoints": 40,
    "wins": 12,
    "losses": 10,
}

MATCH: dict[str, object] = {
    "metadata": {"matchId": "LA1_1", "participants": ["player-1"]},
    "info": {
        "gameMode": "CLASSIC",
        "gameDuration": 1865,
        "gameEndTimestamp": 1_700_000_000_000,
        "participants": [
            {
                "puuid": "player-1",
                "championName": "Ahri",
                "kills": 7,
                "deaths": 2,
                "assists": 9,
                "win": True,
            }
        ],
    },
}
