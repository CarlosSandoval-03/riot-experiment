"""Response models. They declare only the fields this project uses; Pydantic ignores the rest."""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class RiotModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class Account(RiotModel):
    puuid: str
    game_name: str | None = None
    tag_line: str | None = None


class LeagueEntry(RiotModel):
    queue_type: str
    # Some queues, such as Arena, have no tier or division.
    tier: str | None = None
    rank: str | None = None
    league_points: int
    wins: int
    losses: int


class Participant(RiotModel):
    puuid: str
    champion_name: str
    kills: int
    deaths: int
    assists: int
    win: bool


class MatchMetadata(RiotModel):
    match_id: str


class MatchInfo(RiotModel):
    game_mode: str
    game_duration: int
    game_end_timestamp: int | None = None
    participants: list[Participant]

    @property
    def duration_seconds(self) -> int:
        # Before patch 11.20 Riot sent milliseconds and omitted gameEndTimestamp.
        if self.game_end_timestamp is None:
            return self.game_duration // 1000
        return self.game_duration


class Match(RiotModel):
    metadata: MatchMetadata
    info: MatchInfo

    def participant(self, puuid: str) -> Participant | None:
        return next((p for p in self.info.participants if p.puuid == puuid), None)
