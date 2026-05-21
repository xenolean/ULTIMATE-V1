from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean, pct_change, stdev


class RelativeExtremes(Strategy):
    name = "relative_extremes"
    modes = ("BACK", "FWD-M", "FWD-A", "LIVE")
    asset_classes = ("crypto", "commodities")

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        eligible = {s: c for s, c in universe.items() if len(c) >= 8}
        if len(eligible) < 3:
            return []
        returns = {s: pct_change(c[-8].close, c[-1].close) for s, c in eligible.items()}
        peer = [v for k, v in returns.items() if k != symbol]
        dispersion = stdev(list(returns.values()))
        if dispersion < 0.005:
            return []
        z = 0 if stdev(peer) == 0 else (returns[symbol] - mean(peer)) / stdev(peer)
        if abs(z) < 2:
            return []
        side = "short" if z > 0 else "long"
        entry, stop, target = side_prices(candles, side, 0.025)
        return [Signal(candles[-1].ts, symbol, self.name, side, min(abs(z) / 4, 1), entry, stop, target,
                       f"cross-sectional extreme z={z:.2f}; dispersion={dispersion:.4f}", self.modes)]
