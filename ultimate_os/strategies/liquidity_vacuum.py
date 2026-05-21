from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean


class LiquidityVacuum(Strategy):
    name = "liquidity_vacuum"
    modes = ("FWD-A", "LIVE")
    asset_classes = ("crypto",)

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        if len(candles) < 35:
            return []
        spreads = [c.bid_ask_spread_bps for c in candles[-30:]]
        volumes = [c.volume for c in candles[-30:]]
        spread_wide = candles[-1].bid_ask_spread_bps > max(mean(spreads) * 1.5, 8)
        depth_proxy_thin = candles[-1].volume < mean(volumes) * 0.75
        if not (spread_wide and depth_proxy_thin):
            return []
        side = "short" if candles[-1].close < candles[-2].close else "long"
        entry, stop, target = side_prices(candles, side, 0.0015)
        return [Signal(candles[-1].ts, symbol, self.name, side, 0.5, entry, stop, target,
                       "L2 proxy: wide spread and thin-volume vacuum; requires live order-book validation", self.modes)]
