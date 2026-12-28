import os

from dotenv import find_dotenv, load_dotenv

from riot_experiment.errors import ConfigError

API_KEY_VARIABLE = "RIOT_API_KEY"


def load_api_key() -> str:
    """Read the API key from the environment, falling back to a local .env file."""
    load_dotenv(find_dotenv(usecwd=True))
    api_key = os.environ.get(API_KEY_VARIABLE, "").strip()
    if not api_key:
        raise ConfigError(f"{API_KEY_VARIABLE} is not set. Copy .env.example to .env and add it.")
    return api_key
