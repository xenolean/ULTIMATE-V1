from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean, stdev


class AdaptiveBasisMR(Strategy):
    name = "adaptive_basis_mr"
    modes = ("BACK", "FWD-A", "LIVE")
    asset_classes = ("crypto",)

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        if len(candles) < 60:
            return []
        closes = [c.close for c in candles[-60:]]
        funding = mean([c.funding_rate for c in candles[-60:]])
        basis_proxy = [(c.close - mean(closes[max(0, i - 25) : i + 1])) / c.close for i, c in enumerate(candles[-60:])]
        sd = stdev(basis_proxy[-40:])
        if sd == 0:
            return []
        z = (basis_proxy[-1] - mean(basis_proxy[-40:]) - funding * 8) / sd
        if abs(z) < 2:
            return []
        side = "short" if z > 0 else "long"
        entry, stop, target = side_prices(candles, side, 0.015)
        return [Signal(candles[-1].ts, symbol, self.name, side, min(abs(z) / 4, 1), entry, stop, target,
                       f"basis proxy z={z:.2f}; funding-adjusted mean reversion", self.modes)]
