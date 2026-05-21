from __future__ import annotations

import csv
import math
import os
from datetime import datetime, timedelta
from .models import Candle, RunContext
from .config import Config
from .data_sources import DATA_SOURCES
from .utils import synthetic_clock


def provider_order(ctx: RunContext, cfg: Config) -> list[str]:
    order = list(cfg.ci_provider_order if os.getenv("GITHUB_ACTIONS") else cfg.provider_order)
    if not ctx.allow_synthetic:
        order = [p for p in order if p != "synthetic"]
    return [p for p in order if p in ctx.provider_order or not ctx.provider_order]


def load_market_data(ctx: RunContext, cfg: Config) -> tuple[dict[str, list[Candle]], dict[str, str]]:
    errors: dict[str, str] = {}
    for provider in provider_order(ctx, cfg):
        try:
            if provider not in DATA_SOURCES:
                raise RuntimeError("provider not in approved data-source catalog")
            if provider == "csv" and ctx.data_path:
                return _filter_dates(_load_csv(ctx.data_path), ctx), errors
            if provider == "synthetic" and ctx.allow_synthetic:
                return _synthetic(ctx.symbols, _effective_rows(ctx), _effective_start(ctx)), errors
            source = DATA_SOURCES[provider]
            raise RuntimeError(f"{source.name} connector declared but not implemented in offline starter build")
        except Exception as exc:
            errors[provider] = str(exc)
    raise RuntimeError(f"no market data provider succeeded: {errors}")


def _load_csv(path: str) -> dict[str, list[Candle]]:
    out: dict[str, list[Candle]] = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            ts = datetime.fromisoformat(row["ts"])
            symbol = row["symbol"].upper()
            candle = Candle(
                ts=ts,
                symbol=symbol,
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
                volume=float(row.get("volume", 0) or 0),
                funding_rate=float(row.get("funding_rate", 0) or 0),
                open_interest=float(row.get("open_interest", 0) or 0),
                bid_ask_spread_bps=float(row.get("bid_ask_spread_bps", 0) or 0),
                freshness_ts=ts,
                provider="csv",
            )
            out.setdefault(symbol, []).append(candle)
    return out


def _synthetic(symbols: list[str], rows: int, start: datetime | None = None) -> dict[str, list[Candle]]:
    data: dict[str, list[Candle]] = {}
    for n, symbol in enumerate(symbols):
        price = 100 + n * 35
        series: list[Candle] = []
        for i, ts in enumerate(synthetic_clock(rows, start)):
            trend = 0.35 if n % 2 == 0 else -0.12
            drift = trend + math.sin(i / 37 + n) * 0.35 + math.cos(i / 83) * 0.15
            shock = 2.0 if i % 191 == 0 and i else 0.0
            open_px = max(1, price)
            close = max(1, open_px * (1 + (drift + shock) / 1000))
            high = max(open_px, close) * 1.002
            low = min(open_px, close) * 0.998
            volume = 50_000 + 3_000 * abs(math.sin(i / 11 + n))
            funding = 0.0002 * math.sin(i / 97 + n)
            open_interest = 1_000_000 + i * 400 + n * 50_000
            spread_bps = 5 + (12 if i % 157 == 0 else 0)
            series.append(Candle(ts, symbol, open_px, high, low, close, volume, funding, open_interest,
                                 spread_bps, ts, "synthetic"))
            price = close
        data[symbol] = series
    return data


def _filter_dates(data: dict[str, list[Candle]], ctx: RunContext) -> dict[str, list[Candle]]:
    filtered: dict[str, list[Candle]] = {}
    for symbol, candles in data.items():
        rows = [c for c in candles if (ctx.start is None or c.ts >= ctx.start) and (ctx.end is None or c.ts <= ctx.end)]
        if ctx.scan_profile == "fast" and ctx.warmup_rows > 0:
            rows = rows[-ctx.warmup_rows:]
        filtered[symbol] = rows[:ctx.rows] if ctx.rows > 0 and ctx.scan_profile == "full" else rows
    return filtered


def _effective_rows(ctx: RunContext) -> int:
    if ctx.scan_profile == "full":
        return max(ctx.rows, 1)
    return max(min(ctx.rows, ctx.warmup_rows), 120)


def _effective_start(ctx: RunContext) -> datetime | None:
    if ctx.scan_profile == "full" or not ctx.end:
        return ctx.start
    return ctx.end - timedelta(minutes=_effective_rows(ctx) - 1)
