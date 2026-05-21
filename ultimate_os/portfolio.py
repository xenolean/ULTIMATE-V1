from dataclasses import dataclass, field
from .models import Fill


@dataclass
class Portfolio:
    starting_equity: float
    cash: float
    realized_pnl: float = 0.0
    fees: float = 0.0
    slippage: float = 0.0
    fills: list[Fill] = field(default_factory=list)
    invariant_warnings: list[str] = field(default_factory=list)

    @classmethod
    def create(cls, equity: float) -> "Portfolio":
        return cls(equity, equity)

    @property
    def equity(self) -> float:
        return self.cash + self.realized_pnl

    def apply_fill(self, fill: Fill) -> None:
        self.fills.append(fill)
        self.fees += fill.fees
        self.slippage += fill.slippage * fill.qty
        self.cash -= fill.fees
        if self.cash < -0.01:
            self.invariant_warnings.append("cash went negative after fees")
