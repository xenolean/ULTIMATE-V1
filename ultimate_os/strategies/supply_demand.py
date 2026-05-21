from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean


class SupplyDemandDrift(Strategy):
    name = "supply_demand_drift"
    modes = ("BACK", "FWD-M", "FWD-A", "LIVE")
    asset_classes = ("crypto", "commodities")

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        if len(candles) < 100:
            return []
        flow_proxy = mean([c.volume for c in candles[-5:]]) / max(mean([c.volume for c in candles[-90:]]), 1)
        trend_ok = candles[-1].close > mean([c.close for c in candles[-20:]])
        if flow_proxy < 1.2 or not trend_ok:
            return []
        entry, stop, target = side_prices(candles, "long", 0.05)
        fresh = candles[-1].freshness_ts or candles[-1].ts
        return [Signal(candles[-1].ts, symbol, self.name, "long", min(flow_proxy / 2, 1), entry, stop, target,
                       f"structural flow proxy={flow_proxy:.2f}; freshness={fresh.isoformat()}", self.modes)]
