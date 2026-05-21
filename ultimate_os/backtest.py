from .config import Config
from .data import load_market_data
from .execution import simulate_fill
from .models import RunContext
from .portfolio import Portfolio
from .regime import classify
from .risk import build_order
from .strategies import registry


def run(ctx: RunContext, cfg: Config) -> dict[str, object]:
    data, provider_errors = load_market_data(ctx, cfg)
    strategies = registry()
    selected = [strategies[s] for s in ctx.strategies if s in strategies]
    portfolio = Portfolio.create(cfg.starting_equity)
    signals = []
    orders = []
    regimes = {s: classify(c) for s, c in data.items()}
    for symbol, candles in data.items():
        if not regimes[symbol]["tradeable"]:
            continue
        for strat in selected:
            if ctx.mode not in strat.modes:
                continue
            for signal in strat.generate(symbol, candles, data):
                signals.append(signal)
                order = build_order(signal, portfolio.equity, ctx, cfg)
                orders.append(order)
                fill = simulate_fill(order, cfg)
                if fill:
                    order.status = "filled"
                    portfolio.apply_fill(fill)
    return {
        "ctx": ctx,
        "data": data,
        "provider_errors": provider_errors,
        "regimes": regimes,
        "signals": signals,
        "orders": orders,
        "portfolio": portfolio,
        "metrics": _metrics(portfolio, signals),
    }


def _metrics(portfolio: Portfolio, signals: list[object]) -> dict[str, float]:
    trades = len(portfolio.fills)
    return {
        "trade_count": float(trades),
        "ending_equity": portfolio.equity,
        "net_pnl": portfolio.equity - portfolio.starting_equity,
        "fees": portfolio.fees,
        "slippage": portfolio.slippage,
        "signal_count": float(len(signals)),
        "oos_sharpe": 0.0,
        "max_drawdown_pct": 0.0,
        "win_rate_pct": 0.0,
        "avg_win_loss": 0.0,
        "min_trades": float(trades),
        "paper_months": 0.0,
    }
