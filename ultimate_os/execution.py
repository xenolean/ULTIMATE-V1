from .config import Config
from .models import Fill, Order


def simulate_fill(order: Order, cfg: Config) -> Fill | None:
    if order.status == "rejected" or order.qty <= 0:
        return None
    sig = order.signal
    direction = 1 if sig.side == "long" else -1
    spread = sig.entry * cfg.spread_bps / 10_000
    slippage = sig.entry * cfg.slippage_bps_liquid / 10_000
    impact = sig.entry * cfg.impact_coeff * min(order.notional / 1_000_000, 0.05)
    fill_price = sig.entry + direction * (spread / 2 + slippage + impact)
    fees = order.notional * cfg.commission_bps / 10_000
    return Fill(sig.ts, sig.symbol, sig.strategy, sig.side, order.qty, fill_price, fees, slippage + impact)
