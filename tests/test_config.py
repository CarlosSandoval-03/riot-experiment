from pathlib import Path

import pytest

from riot_experiment.config import load_api_key
from riot_experiment.errors import ConfigError


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Setting before deleting makes monkeypatch remove whatever load_dotenv adds.
    monkeypatch.setenv("RIOT_API_KEY", "placeholder")
    monkeypatch.delenv("RIOT_API_KEY")
    monkeypatch.chdir(tmp_path)


def test_reads_key_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RIOT_API_KEY", " from-environment ")
    assert load_api_key() == "from-environment"


def test_reads_key_from_dotenv_file(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("RIOT_API_KEY=from-file\n")
    assert load_api_key() == "from-file"


def test_environment_wins_over_dotenv_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("RIOT_API_KEY=from-file\n")
    monkeypatch.setenv("RIOT_API_KEY", "from-environment")
    assert load_api_key() == "from-environment"


def test_missing_key_is_a_config_error() -> None:
    with pytest.raises(ConfigError, match="RIOT_API_KEY"):
        load_api_key()
