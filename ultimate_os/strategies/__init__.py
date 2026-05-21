from .adaptive_basis import AdaptiveBasisMR
from .kalman_spread import KalmanSpread
from .liquidity_vacuum import LiquidityVacuum
from .liquidation_cascade import LiquidationCascade
from .narrative_momentum import NarrativeMomentum
from .pca_neutral import PCAFactorNeutral
from .relative_extremes import RelativeExtremes
from .relative_value import CryptoRelativeValue
from .supply_demand import SupplyDemandDrift


def registry():
    items = [
        AdaptiveBasisMR(),
        KalmanSpread(),
        LiquidityVacuum(),
        LiquidationCascade(),
        NarrativeMomentum(),
        PCAFactorNeutral(),
        RelativeExtremes(),
        CryptoRelativeValue(),
        SupplyDemandDrift(),
    ]
    return {item.name: item for item in items}
