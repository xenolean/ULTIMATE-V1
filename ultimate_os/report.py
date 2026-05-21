from datetime import datetime
from pathlib import Path
from .data_sources import describe_provider
from .risk import alpha_proof_gate


def render(result: dict[str, object]) -> str:
    ctx = result["ctx"]
    metrics = result["metrics"]
    portfolio = result["portfolio"]
    signals = result["signals"]
    orders = result["orders"]
    data = result["data"]
    provider_errors = result["provider_errors"]
    regimes = result["regimes"]
    live_ok, live_failures = alpha_proof_gate(metrics)
    lines = []
    add = lines.append
    add("ULTIMATE TRADING OS BACKTEST / FORWARD AUDIT REPORT")
    add("=" * 72)
    add(f"Generated UTC: {datetime.utcnow().isoformat(timespec='seconds')}")
    add("")
    add("RUN AUDIT")
    add(f"Mode: {ctx.mode}")
    add(f"Symbols: {', '.join(ctx.symbols)}")
    add(f"Strategies: {', '.join(ctx.strategies)}")
    add(f"Provider order: {' -> '.join(ctx.provider_order)}")
    add(f"Synthetic allowed: {ctx.allow_synthetic}")
    add(f"Start date: {ctx.start.isoformat() if ctx.start else 'not specified'}")
    add(f"End date: {ctx.end.isoformat() if ctx.end else 'not specified'}")
    add(f"Row limit: {ctx.rows}")
    add(f"Scan profile: {ctx.scan_profile}")
    add(f"Warmup rows used in fast profile: {ctx.warmup_rows}")
    add("")
    add("RUN CONFIGURATION")
    add(f"Submit orders: {ctx.submit_orders}")
    add(f"Telegram requested: {ctx.telegram}")
    add(f"Data path: {ctx.data_path or 'not provided'}")
    add("")
    add("DATA SOURCE STACK AUDIT")
    for provider in ctx.provider_order:
        add(describe_provider(provider))
    add("Minimum commodity stack: yahoo -> fred -> eia -> usda -> gdelt -> noaa")
    add("Minimum crypto stack: binance_futures -> binance -> bybit -> okx -> hyperliquid")
    add("")
    add("SYMBOL DATA DETAIL")
    for symbol, candles in data.items():
        provider = candles[-1].provider if candles else "none"
        add(f"{symbol}: bars={len(candles)} provider={provider} first={candles[0].ts} last={candles[-1].ts}")
    add("")
    add("REGIME AUDIT")
    for symbol, regime in regimes.items():
        add(f"{symbol}: {regime}")
    add("")
    add("SIGNAL INTENT DETAIL")
    if not signals:
        add("No signals fired.")
    for sig in signals[:50]:
        add(f"{sig.ts} {sig.strategy} {sig.symbol} {sig.side} strength={sig.strength:.2f} reason={sig.rationale}")
    add("")
    add("ORDER / FILL DETAIL")
    if not orders:
        add("No orders planned.")
    for order in orders[:50]:
        add(f"{order.signal.symbol} {order.signal.strategy} {order.signal.side} qty={order.qty:.6f} "
            f"notional={order.notional:.2f} status={order.status} reason={order.reason or 'ok'}")
    add("")
    add("ACCOUNTING INTEGRITY AUDIT")
    add(f"Starting equity: {portfolio.starting_equity:.2f}")
    add(f"Ending equity: {metrics['ending_equity']:.2f}")
    add(f"Net PnL: {metrics['net_pnl']:.2f}")
    add(f"Fees: {metrics['fees']:.2f}")
    add(f"Slippage estimate: {metrics['slippage']:.2f}")
    add(f"Invariant warnings: {portfolio.invariant_warnings or 'none'}")
    add("")
    add("EXECUTION REALISM AUDIT")
    add("Signal t -> execution t+1 principle: enforced by order planner design, not tick-perfect in synthetic smoke mode.")
    add("Modeled costs: commission, half-spread, slippage, and market impact.")
    if ctx.scan_profile == "fast":
        add("Fast scan: requested date window is preserved, but signal evaluation uses trailing warmup bars for speed.")
    add("Hard limitations: offline starter build cannot verify real L2 depth, borrow availability, latency, or venue outages.")
    add("")
    add("STATISTICAL VALIDITY")
    add(f"Trades: {metrics['trade_count']:.0f}")
    add(f"Minimum viable trades required before live trust: 200")
    add("Out-of-sample split: required by policy; synthetic smoke run is not alpha evidence.")
    add("Monte Carlo: required before LIVE; not considered passed unless real trade distribution exists.")
    add("")
    add("PROVIDER ERROR LOG")
    if not provider_errors:
        add("No provider errors recorded.")
    for provider, error in provider_errors.items():
        add(f"{provider}: {error}")
    add("")
    add("ALPHA PROOF GATE")
    add(f"LIVE eligible: {'YES' if live_ok else 'NO'}")
    add(f"Failures: {live_failures or 'none'}")
    add("")
    add("QUANT VERDICT FLAGS")
    add("BIAS RISK DETECTED: YES - live venue, L2, and OOS proof are not validated in smoke mode.")
    add("QUESTIONABLE BACKTEST: YES unless run on real, audited data with 200+ OOS trades.")
    add("PRODUCTION READY: NO until alpha proof gate and operator review pass.")
    add("")
    add("REALISM VERDICT DETAIL")
    add("This report is intentionally conservative. Clean synthetic output is not evidence of edge.")
    add("Use BACK for research, FWD-M for manual approval, FWD-A only after paper validation, LIVE only after proof.")
    add("")
    add("PLAIN ENGLISH SUMMARY")
    add("The system ran and produced an audit trail. Treat this as infrastructure validation, not proof the strategies make money.")
    return "\n".join(lines) + "\n"


def write_report(result: dict[str, object], output_dir: str = "outputs/reports") -> Path:
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    report_path = path / "latest_report.txt"
    report_path.write_text(render(result), encoding="utf-8")
    return report_path
