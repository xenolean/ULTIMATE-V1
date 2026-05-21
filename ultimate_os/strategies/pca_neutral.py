from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean, pct_change, zscore


class PCAFactorNeutral(Strategy):
    name = "pca_factor_neutral"
    modes = ("BACK", "FWD-M", "FWD-A", "LIVE")
    asset_classes = ("crypto", "stocks")

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        eligible = {s: c for s, c in universe.items() if len(c) >= 91}
        if len(eligible) < 5 or len(candles) < 91:
            return []
        market_rets = []
        for i in range(-30, 0):
            market_rets.append(mean([pct_change(c[i - 1].close, c[i].close) for c in eligible.values()]))
        own_rets = [pct_change(candles[i - 1].close, candles[i].close) for i in range(-30, 0)]
        residual = sum(own_rets[-5:]) - sum(market_rets[-5:])
        z = zscore(residual, [sum([pct_change(c[i - 6].close, c[i].close) for i in range(-25, 0, 5)]) for c in eligible.values()])
        if abs(z) < 1.8:
            return []
        side = "long" if z > 0 else "short"
        entry, stop, target = side_prices(candles, side, 0.03)
        return [Signal(candles[-1].ts, symbol, self.name, side, min(abs(z) / 3, 1), entry, stop, target,
                       f"factor residual z={z:.2f}; beta-neutral sizing required", self.modes)]
