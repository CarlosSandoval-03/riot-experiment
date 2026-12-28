import pytest

from riot_experiment.routing import Platform, Region


@pytest.mark.parametrize(
    ("platform", "region"),
    [
        (Platform.LA1, Region.AMERICAS),
        (Platform.KR, Region.ASIA),
        (Platform.EUW1, Region.EUROPE),
        (Platform.OC1, Region.SEA),
    ],
)
def test_platform_region(platform: Platform, region: Region) -> None:
    assert platform.region is region


@pytest.mark.parametrize("platform", list(Platform))
def test_accounts_are_never_requested_from_sea(platform: Platform) -> None:
    assert platform.account_region in {Region.AMERICAS, Region.ASIA, Region.EUROPE}
