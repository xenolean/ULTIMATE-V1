from .config import Config
from .models import Order, RunContext, Signal


ALPHA_GATE = {
    "oos_sharpe": 1.5,
    "max_drawdown_pct": 12.0,
    "win_rate_pct": 50.0,
    "avg_win_loss": 1.2,
    "min_trades": 200,
    "paper_months": 3,
}


def alpha_proof_gate(metrics: dict[str, float]) -> tuple[bool, list[str]]:
    failures = []
    for key, required in ALPHA_GATE.items():
        value = metrics.get(key, 0)
        if value < required and key != "max_drawdown_pct":
            failures.append(f"{key}={value:.2f} below required {required}")
        if key == "max_drawdown_pct" and value > required:
            failures.append(f"max_drawdown_pct={value:.2f} above allowed {required}")
    return not failures, failures


def build_order(signal: Signal, equity: float, ctx: RunContext, cfg: Config) -> Order:
    if ctx.mode not in signal.mode_allowed:
        return Order(signal, 0, 0, "none", "rejected", f"{signal.strategy} not allowed in {ctx.mode}")
    if ctx.mode == "LIVE":
        return Order(signal, 0, 0, "none", "rejected", "LIVE requires alpha proof file and operator approval")
    risk_budget = equity * cfg.risk_per_trade * max(0.25, signal.strength)
    stop_dist = abs(signal.entry - signal.stop)
    qty = 0 if stop_dist == 0 else risk_budget / stop_dist
    notional = qty * signal.entry
    max_notional = equity * cfg.max_position_pct
    if notional > max_notional:
        qty = max_notional / signal.entry
        notional = max_notional
    if notional <= 0:
        return Order(signal, 0, 0, "none", "rejected", "zero notional after risk sizing")
    return Order(signal, qty, notional, "limit" if signal.strategy != "liquidation_cascade" else "market")
