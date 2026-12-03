"""PRD §3.2: which section each market belongs to; the database's section check mirrors this."""

from collections.abc import Mapping
from types import MappingProxyType

from app.schemas.enums import Market, MarketSection

_SECTIONS: dict[MarketSection, tuple[Market, ...]] = {
    MarketSection.MAIN: (
        Market.HOME_WIN_1,
        Market.AWAY_WIN_2,
        Market.DOUBLE_CHANCE_1X,
        Market.DOUBLE_CHANCE_X2,
        Market.DRAW_NO_BET_HOME,
        Market.DRAW_NO_BET_AWAY,
        Market.HOME_1UP,
        Market.AWAY_1UP,
    ),
    MarketSection.GOALS: (
        Market.OVER_1_5_GOALS,
        Market.OVER_2_5_GOALS,
        Market.UNDER_3_5_GOALS,
        Market.UNDER_4_5_GOALS,
        Market.BTTS_YES,
        Market.BTTS_NO,
        Market.GOAL_IN_BOTH_HALVES,
        Market.HOME_OVER_0_5,
        Market.HOME_OVER_1_5,
        Market.AWAY_OVER_0_5,
        Market.AWAY_OVER_1_5,
    ),
    MarketSection.HALF: (
        Market.HT_DRAW_X,
        Market.HT_DNB_HOME,
        Market.HT_DNB_AWAY,
        Market.HT_OVER_0_5_GOALS,
        Market.HT_DOUBLE_CHANCE_1X,
        Market.HT_DOUBLE_CHANCE_X2,
        Market.SECOND_HALF_BTTS_YES,
        Market.SECOND_HALF_OVER_0_5,
    ),
    MarketSection.SPECIALS: (
        Market.HOME_WIN_AND_OVER_1_5,
        Market.AWAY_WIN_AND_OVER_1_5,
        Market.DOUBLE_CHANCE_1X_AND_OVER_1_5,
        Market.DOUBLE_CHANCE_X2_AND_OVER_1_5,
        Market.HOME_SCORE_BOTH_HALVES,
        Market.AWAY_SCORE_BOTH_HALVES,
        Market.HOME_OR_OVER_2_5,
        Market.AWAY_OR_OVER_2_5,
    ),
}

MARKET_SECTION: Mapping[Market, MarketSection] = MappingProxyType(
    {market: section for section, markets in _SECTIONS.items() for market in markets}
)
