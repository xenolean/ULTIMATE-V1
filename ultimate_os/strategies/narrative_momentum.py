from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean, pct_change, stdev


class NarrativeMomentum(Strategy):
    name = "narrative_momentum"
    modes = ("BACK", "FWD-M", "FWD-A", "LIVE")
    asset_classes = ("crypto", "stocks")

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        if len(candles) < 45:
            return []
        closes = [c.close for c in candles]
        volumes = [c.volume for c in candles]
        ret20 = pct_change(closes[-21], closes[-1])
        vol_z = 0 if stdev(volumes[-30:]) == 0 else (volumes[-1] - mean(volumes[-30:])) / stdev(volumes[-30:])
        score = ret20 * 8 + vol_z * 0.25
        if score < 1.5:
            return []
        entry, stop, target = side_prices(candles, "long", 0.08)
        return [Signal(candles[-1].ts, symbol, self.name, "long", min(score / 4, 1), entry, stop, target,
                       f"narrative proxy score={score:.2f}; momentum and volume expansion", self.modes)]
