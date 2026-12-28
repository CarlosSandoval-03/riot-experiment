# riot-experiment

A small Python project for trying out the Riot Games API. It has a typed client for a few League of Legends endpoints and a command that runs small data analysis pipelines on them.

## Setup

You need [uv](https://docs.astral.sh/uv/) and an API key from the [Riot developer portal](https://developer.riotgames.com/).

```sh
uv sync
cp .env.example .env
```

Put your key in `.env`, which Git ignores. Development keys expire after 24 hours, so if you start getting 401 or 403 errors, generate a new one in the portal.

## Command line

```sh
uv run riot-experiment player-summary "Name#TAG"
uv run riot-experiment champion-performance "Name#TAG" --platform la1 --matches 20
```

`player-summary` shows rank and recent matches. `champion-performance` shows win rate and KDA per champion.

The default platform is `la1` (LAN). `uv run riot-experiment player-summary --help` lists the others.

## Adding a pipeline

A pipeline is a function in `main.py` that takes a client and a `PlayerQuery` and chains steps:

```python
def champion_performance(client: RiotClient, query: PlayerQuery) -> None:
    """Show win rate and KDA per champion over recent matches."""
    account = client.get_account(query.game_name, query.tag_line)
    matches = extract.recent_matches(client, account.puuid, query.match_count)
    performances = transform.player_performances(matches, account.puuid)
    stats = transform.stats_by_champion(performances)

    report.print_section("Champions", map(report.format_champion_stats, stats))
```

Add it to `PIPELINES` in the same file and it becomes a command, with the docstring as its help text. The steps go in three modules:

- `extract.py` fetches data that takes more than one request.
- `transform.py` computes results, without requests or printing.
- `report.py` formats and prints.

## From Python

```python
from riot_experiment.client import RiotClient
from riot_experiment.config import load_api_key
from riot_experiment.routing import Platform

with RiotClient(load_api_key(), Platform.LA1) as client:
    account = client.get_account("Name", "TAG")
    for match_id in client.get_match_ids(account.puuid, count=3):
        print(client.get_match(match_id).info.game_mode)
```

| Method | Riot API |
| --- | --- |
| `get_account` | account-v1, by Riot ID |
| `get_league_entries` | league-v4, by PUUID |
| `get_match_ids` | match-v5, by PUUID |
| `get_match` | match-v5, by match ID |

You choose a platform and the client works out which regional host each endpoint needs.

When Riot answers 429 with a `Retry-After` header, the client waits that long and tries again, up to two times. Other failed responses raise an exception from `errors.py`.

## Development

```sh
uv run pytest
uv run mypy
uvx basedpyright
uv run ruff check
uv run ruff format
```

mypy and basedpyright both run in strict mode. basedpyright is the checker built into Zed, and its settings in `pyproject.toml` point it at `.venv`.

The tests use fake HTTP responses, so they need neither a key nor a network connection.

Conventions for code and commits are in [CLAUDE.md](CLAUDE.md).

This project isn't endorsed by Riot Games.
