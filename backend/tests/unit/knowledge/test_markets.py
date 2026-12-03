from collections import Counter

from app.knowledge.markets import MARKET_SECTION
from app.schemas.enums import Market, MarketSection


def test_every_market_has_exactly_one_section() -> None:
    assert set(MARKET_SECTION) == set(Market)
    assert len(Market) == 35


def test_section_sizes_match_prd() -> None:
    sizes = Counter(MARKET_SECTION.values())
    assert sizes == {
        MarketSection.MAIN: 8,
        MarketSection.GOALS: 11,
        MarketSection.HALF: 8,
        MarketSection.SPECIALS: 8,
    }
