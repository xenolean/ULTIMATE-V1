from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices


class CryptoRelativeValue(Strategy):
    name = "crypto_relative_value"
    modes = ("BACK", "FWD-A", "LIVE")
    asset_classes = ("crypto",)

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        if len(candles) < 50:
            return []
        spread_cost = max(candles[-1].bid_ask_spread_bps, 5) / 10_000
        funding_edge = abs(candles[-1].funding_rate)
        if funding_edge < spread_cost * 2:
            return []
        side = "short" if candles[-1].funding_rate > 0 else "long"
        entry, stop, target = side_prices(candles, side, 0.012)
        return [Signal(candles[-1].ts, symbol, self.name, side, min(funding_edge / 0.001, 1), entry, stop, target,
                       f"funding edge={funding_edge:.5f} exceeds modeled cost={spread_cost:.5f}", self.modes)]
