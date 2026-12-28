# riot-experiment

Playground for the Riot Games API. Python 3.15, managed with uv.

## Commands

- `uv sync`: install dependencies
- `uv run pytest`: run tests with coverage
- `uv run mypy`: type check `src` and `tests`
- `uvx basedpyright`: strict check used by the editor (Zed)
- `uv run ruff check --fix && uv run ruff format`: lint and format
- `uv run riot-experiment player-summary "Name#TAG"`: call the real API

Run the tests, mypy, basedpyright and ruff before calling a change done.

## Layout

- `src/riot_experiment/main.py`: pipeline definitions and the `PIPELINES` registry, nothing else
- `extract.py`: steps that combine several API requests
- `transform.py`: pure computations on data in memory
- `report.py`: formatting and printing
- `cli.py`: argument parsing, error reporting and running the chosen pipeline
- `client.py`: HTTP requests, retries and error mapping
- `models.py`: Pydantic models for responses
- `routing.py`: platforms and the regions they belong to
- `config.py`: API key loading
- `errors.py`: exceptions
- `tests/`: one file per module, with sample responses in `payloads.py`

## Pipelines

- A pipeline is a plain function that reads as a list of steps. Move loops, calculations and formatting into the step modules.
- Give each pipeline a one-line docstring; the command line shows it as help.
- When a step module gets too long, turn it into a package.

## Code

- Write code, comments and documentation in English.
- Type every function, tests included. mypy and basedpyright run in strict mode. Avoid `Any`, and give a reason next to any `type: ignore`.
- Pick the simplest thing that works. Add an abstraction when a second real use appears.
- Keep functions short and name things so the code reads without help.
- Comment only what the code cannot say, such as an API quirk or the reason for an odd choice. Do not restate the code.
- Raise exceptions from `errors.py` for expected failures. Do not swallow exceptions.
- Add dependencies with `uv add` (`--dev` for tooling) and commit `uv.lock`. Check the standard library first.

## Riot API

- Check paths and fields in the [API reference](https://developer.riotgames.com/apis) before adding an endpoint.
- account-v1 and match-v5 use regional hosts; league-v4 uses platform hosts. account-v1 is not available on `sea`.
- Identify players by PUUID. PUUIDs are encrypted per API key, so they cannot be reused with another key.
- Respect `Retry-After`. Riot can disable keys that ignore it.
- Declare only the model fields we use, and make a field optional when Riot may omit it.
- Never print, log or commit the API key. It belongs in `.env`.

## Tests

- Unit tests never touch the network. Use `httpx.MockTransport` and inject `sleep`.
- Test behaviour through public functions. A bug fix comes with a test that fails without it.

## Git

- Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`. One logical change per commit.
- Sign commits (`git commit -S`).
- Never add Claude as co-author.
- Do not push, tag or open a pull request without asking first.
- Follow [Semantic Versioning](https://semver.org/). Change the version with `uv version --bump patch|minor|major`: `fix` is a patch, `feat` is a minor, a breaking change is a major. While on 0.x, a breaking change bumps the minor.

## Writing

Keep documentation short and concrete. Avoid sales language, filler, emoji and decorative formatting.
