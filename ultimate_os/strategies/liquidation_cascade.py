from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import pct_change, stdev


class LiquidationCascade(Strategy):
    name = "liquidation_cascade"
    modes = ("FWD-A", "LIVE")
    asset_classes = ("crypto",)

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        if len(candles) < 40:
            return []
        rets = [pct_change(candles[i - 1].close, candles[i].close) for i in range(1, len(candles))]
        recent = sum(rets[-3:])
        oi_delta = candles[-1].open_interest - candles[-24].open_interest if candles[-1].open_interest else 0
        funding = candles[-1].funding_rate
        stress = abs(recent) / max(stdev(rets[-30:]), 0.0001) + abs(funding) * 1000 + max(oi_delta, 0) / 1_000_000
        if stress < 2.5:
            return []
        side = "short" if recent < 0 and funding > 0 else "long" if recent > 0 and funding < 0 else ""
        if not side:
            return []
        entry, stop, target = side_prices(candles, side, 0.015)
        return [Signal(candles[-1].ts, symbol, self.name, side, min(stress / 6, 1), entry, stop, target,
                       f"cascade stress={stress:.2f}; funding={funding:.5f}", self.modes)]
