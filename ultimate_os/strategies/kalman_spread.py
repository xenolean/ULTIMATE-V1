from ..models import Candle, Signal
from ..strategy_base import Strategy, side_prices
from ..utils import mean, stdev


class KalmanSpread(Strategy):
    name = "kalman_spread"
    modes = ("BACK", "FWD-M", "FWD-A", "LIVE")
    asset_classes = ("crypto", "commodities")

    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        peers = [s for s in universe if s != symbol and len(universe[s]) >= len(candles)]
        if len(candles) < 100 or not peers:
            return []
        peer = universe[peers[0]][-100:]
        own = candles[-100:]
        beta = own[0].close / max(peer[0].close, 1)
        spreads = []
        for a, b in zip(own, peer):
            beta = 0.94 * beta + 0.06 * (a.close / max(b.close, 1))
            spreads.append(a.close - beta * b.close)
        sd = stdev(spreads[-60:])
        z = 0 if sd == 0 else (spreads[-1] - mean(spreads[-60:])) / sd
        if abs(z) < 2:
            return []
        side = "short" if z > 0 else "long"
        entry, stop, target = side_prices(candles, side, 0.02)
        return [Signal(candles[-1].ts, symbol, self.name, side, min(abs(z) / 4, 1), entry, stop, target,
                       f"dynamic spread dislocation vs {peers[0]} z={z:.2f}", self.modes,
                       {"paired_symbol": peers[0], "hedge_beta": beta})]
