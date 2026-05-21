from abc import ABC, abstractmethod
from .models import Candle, Signal


class Strategy(ABC):
    name: str = "base"
    modes: tuple[str, ...] = ("BACK", "FWD-M", "FWD-A", "LIVE")
    asset_classes: tuple[str, ...] = ()

    @abstractmethod
    def generate(self, symbol: str, candles: list[Candle], universe: dict[str, list[Candle]]) -> list[Signal]:
        raise NotImplementedError


def side_prices(candles: list[Candle], side: str, risk_pct: float = 0.02) -> tuple[float, float, float]:
    entry = candles[-1].close
    if side == "long":
        return entry, entry * (1 - risk_pct), entry * (1 + risk_pct * 2)
    return entry, entry * (1 + risk_pct), entry * (1 - risk_pct * 2)
