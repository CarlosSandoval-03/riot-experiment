from enum import StrEnum


class Region(StrEnum):
    AMERICAS = "americas"
    ASIA = "asia"
    EUROPE = "europe"
    SEA = "sea"


class Platform(StrEnum):
    BR1 = "br1"
    EUN1 = "eun1"
    EUW1 = "euw1"
    JP1 = "jp1"
    KR = "kr"
    LA1 = "la1"
    LA2 = "la2"
    ME1 = "me1"
    NA1 = "na1"
    OC1 = "oc1"
    RU = "ru"
    SG2 = "sg2"
    TR1 = "tr1"
    TW2 = "tw2"
    VN2 = "vn2"

    @property
    def region(self) -> Region:
        """Region that stores the matches played on this platform."""
        match self:
            case Platform.BR1 | Platform.LA1 | Platform.LA2 | Platform.NA1:
                return Region.AMERICAS
            case Platform.JP1 | Platform.KR:
                return Region.ASIA
            case Platform.EUN1 | Platform.EUW1 | Platform.ME1 | Platform.RU | Platform.TR1:
                return Region.EUROPE
            case Platform.OC1 | Platform.SG2 | Platform.TW2 | Platform.VN2:
                return Region.SEA

    @property
    def account_region(self) -> Region:
        # account-v1 is not served from SEA, and any other region can look up any account.
        return Region.ASIA if self.region is Region.SEA else self.region
