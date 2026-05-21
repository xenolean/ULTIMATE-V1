from datetime import datetime, timedelta
import math


def pct_change(a: float, b: float) -> float:
    return 0.0 if a == 0 else (b - a) / a


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def stdev(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((x - m) ** 2 for x in values) / (len(values) - 1))


def zscore(value: float, values: list[float]) -> float:
    sd = stdev(values)
    return 0.0 if sd == 0 else (value - mean(values)) / sd


def rolling(values: list[float], window: int) -> list[list[float]]:
    return [values[max(0, i - window + 1) : i + 1] for i in range(len(values))]


def now_utc() -> datetime:
    return datetime.utcnow()


def synthetic_clock(rows: int, start: datetime | None = None) -> list[datetime]:
    start = start or datetime(2024, 1, 1)
    return [start + timedelta(minutes=i) for i in range(rows)]
