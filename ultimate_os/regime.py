from .models import Candle
from .utils import mean, pct_change, stdev


def classify(candles: list[Candle]) -> dict[str, object]:
    if len(candles) < 60:
        return {"name": "insufficient_data", "tradeable": False, "reason": "less than 60 bars"}
    closes = [c.close for c in candles]
    rets = [pct_change(closes[i - 1], closes[i]) for i in range(1, len(closes))]
    fast = mean(closes[-20:])
    slow = mean(closes[-60:])
    vol = stdev(rets[-60:])
    trend = "uptrend" if fast > slow * 1.005 else "downtrend" if fast < slow * 0.995 else "range"
    high_vol = vol > stdev(rets) * 1.25 if len(rets) > 70 else False
    return {
        "name": f"{trend}_{'high_vol' if high_vol else 'normal_vol'}",
        "tradeable": trend != "range" or high_vol,
        "trend": trend,
        "volatility": vol,
        "reason": "range without expansion" if trend == "range" and not high_vol else "regime accepted",
    }
