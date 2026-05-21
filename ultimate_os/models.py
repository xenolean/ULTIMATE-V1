from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Candle:
    ts: datetime
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    funding_rate: float = 0.0
    open_interest: float = 0.0
    bid_ask_spread_bps: float = 0.0
    freshness_ts: datetime | None = None
    provider: str = "unknown"


@dataclass
class Signal:
    ts: datetime
    symbol: str
    strategy: str
    side: str
    strength: float
    entry: float
    stop: float
    target: float
    rationale: str
    mode_allowed: tuple[str, ...]
    metadata: dict[str, object] = field(default_factory=dict)


@dataclass
class Order:
    signal: Signal
    qty: float
    notional: float
    order_type: str
    status: str = "planned"
    reason: str = ""


@dataclass
class Fill:
    ts: datetime
    symbol: str
    strategy: str
    side: str
    qty: float
    price: float
    fees: float
    slippage: float
    realized_pnl: float = 0.0
    status: str = "filled"


@dataclass
class RunContext:
    mode: str
    symbols: list[str]
    strategies: list[str]
    provider_order: list[str]
    data_path: str = ""
    submit_orders: bool = False
    telegram: bool = False
    allow_synthetic: bool = True
    start: datetime | None = None
    end: datetime | None = None
    rows: int = 720
    scan_profile: str = "fast"
    warmup_rows: int = 1200
