from .backtest import run
from .config import Config
from .models import RunContext


def plan(ctx: RunContext, cfg: Config) -> dict[str, object]:
    result = run(ctx, cfg)
    result["forward_note"] = (
        "Forward mode produces a risk-checked order plan. "
        "External execution requires --submit-orders and a broker adapter."
    )
    return result
