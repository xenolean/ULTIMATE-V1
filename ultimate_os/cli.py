import argparse
from datetime import datetime, timedelta
from .backtest import run
from .config import Config
from .forward import plan
from .models import RunContext
from .report import render, write_report
from .strategies import registry
from .telegram import send_trading_report
from .universe import expand_universe, universe_counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ultimate multi-asset trading OS")
    parser.add_argument("--mode", choices=["check", "BACK", "FWD-M", "FWD-A", "LIVE"], default="check")
    parser.add_argument("--symbols", default="")
    parser.add_argument("--universe", choices=["crypto_top50", "stocks_500", "commodities_expanded", "all_major"],
                        default="crypto_top50")
    parser.add_argument("--strategies", default="all")
    parser.add_argument("--data-path", default="")
    parser.add_argument("--start", default="", help="Backtest start date, for example 2024-01-01")
    parser.add_argument("--end", default="", help="Backtest end date, for example 2024-12-31")
    parser.add_argument("--horizon", choices=["1y", "3y", "5y", "10y", "20y"], default="",
                        help="Preset backtest horizon ending at --end or today")
    parser.add_argument("--rows", type=int, default=720, help="Synthetic/connector candle row limit")
    parser.add_argument("--scan-profile", choices=["fast", "full"], default="fast",
                        help="fast preserves date window but evaluates with required warmup tail")
    parser.add_argument("--warmup-rows", type=int, default=1200,
                        help="Rows used for fast profile signal warmup")
    parser.add_argument("--providers", default="")
    parser.add_argument("--no-synthetic", action="store_true")
    parser.add_argument("--submit-orders", action="store_true")
    parser.add_argument("--telegram", action="store_true")
    parser.add_argument("--telegram-dry-run", action="store_true")
    parser.add_argument("--write-report", action="store_true")
    args = parser.parse_args(argv)
    cfg = Config.load()
    reg = registry()
    strategies = list(reg) if args.strategies == "all" else [s.strip() for s in args.strategies.split(",") if s.strip()]
    providers = [p.strip() for p in args.providers.split(",") if p.strip()] or list(cfg.provider_order)
    symbols = [s.strip().upper() for s in args.symbols.split(",") if s.strip()] or expand_universe(args.universe)
    start, end = _date_window(args.start, args.end, args.horizon)
    if args.mode == "check":
        print("ULTIMATE TRADING OS CHECK")
        print(f"Strategies loaded: {', '.join(reg)}")
        print(f"Universes: {universe_counts()}")
        print("Status: OK")
        return 0
    ctx = RunContext(args.mode, symbols, strategies, providers, args.data_path, args.submit_orders,
                     args.telegram, not args.no_synthetic, start, end, args.rows,
                     args.scan_profile, args.warmup_rows)
    result = plan(ctx, cfg) if args.mode in {"FWD-M", "FWD-A", "LIVE"} else run(ctx, cfg)
    text = render(result)
    print(text)
    report_path = None
    if args.write_report:
        report_path = write_report(result)
        print(f"Report written: {report_path}")
    if args.telegram:
        if report_path is None:
            report_path = write_report(result)
            print(f"Report written for Telegram: {report_path}")
        ok, note = send_trading_report(cfg, text, report_path, args.telegram_dry_run)
        print(f"Telegram status: {'OK' if ok else 'FAILED'}")
        print(note)
    return 0


def _parse_date(value: str):
    if not value:
        return None
    from datetime import datetime

    try:
        return datetime.fromisoformat(value)
    except ValueError as exc:
        raise SystemExit(f"Invalid date '{value}'. Use YYYY-MM-DD or ISO datetime.") from exc


def _date_window(start_value: str, end_value: str, horizon: str):
    end = _parse_date(end_value) if end_value else None
    start = _parse_date(start_value) if start_value else None
    if horizon:
        years = int(horizon[:-1])
        end = end or datetime.utcnow()
        start = start or end - timedelta(days=365 * years)
    return start, end
