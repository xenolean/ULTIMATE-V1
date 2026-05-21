from dataclasses import dataclass, field
import os


@dataclass(frozen=True)
class Config:
    starting_equity: float = 100_000.0
    risk_per_trade: float = 0.01
    daily_stop_pct: float = 0.025
    strategy_dd_cap_pct: float = 0.08
    max_position_pct: float = 0.10
    max_correlated_exposure_pct: float = 0.25
    commission_bps: float = 4.0
    slippage_bps_liquid: float = 8.0
    slippage_bps_midcap: float = 40.0
    spread_bps: float = 5.0
    impact_coeff: float = 0.12
    min_trades_backtest: int = 200
    oos_holdout_pct: float = 0.20
    provider_order: tuple[str, ...] = (
        "csv",
        "yahoo",
        "fred",
        "eia",
        "usda",
        "gdelt",
        "noaa",
        "binance_futures",
        "binance",
        "bybit",
        "okx",
        "hyperliquid",
        "alpaca",
        "tiingo",
        "synthetic",
    )
    ci_provider_order: tuple[str, ...] = ("csv", "yahoo", "fred", "gdelt", "tiingo", "alpaca", "synthetic")
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    alpaca_api_key: str = ""
    alpaca_secret_key: str = ""
    tiingo_api_key: str = ""
    binance_api_key: str = ""
    binance_secret_key: str = ""
    fred_api_key: str = ""
    eia_api_key: str = ""
    noaa_api_key: str = ""
    newsapi_key: str = ""
    dune_api_key: str = ""
    google_sheet_id: str = ""
    allow_synthetic: bool = True
    blocked_ci_providers: tuple[str, ...] = ("binance_futures", "binance", "bybit", "okx")
    strategy_defaults: dict[str, dict[str, float]] = field(default_factory=dict)

    @staticmethod
    def load() -> "Config":
        base = Config()
        return Config(
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", base.telegram_bot_token),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", base.telegram_chat_id),
            alpaca_api_key=os.getenv("ALPACA_API_KEY", base.alpaca_api_key),
            alpaca_secret_key=os.getenv("ALPACA_SECRET_KEY", base.alpaca_secret_key),
            tiingo_api_key=os.getenv("TIINGO_API_KEY", base.tiingo_api_key),
            binance_api_key=os.getenv("BINANCE_API_KEY", base.binance_api_key),
            binance_secret_key=os.getenv("BINANCE_SECRET_KEY", base.binance_secret_key),
            fred_api_key=os.getenv("FRED_API_KEY", base.fred_api_key),
            eia_api_key=os.getenv("EIA_API_KEY", base.eia_api_key),
            noaa_api_key=os.getenv("NOAA_API_KEY", base.noaa_api_key),
            newsapi_key=os.getenv("NEWSAPI_KEY", base.newsapi_key),
            dune_api_key=os.getenv("DUNE_API_KEY", base.dune_api_key),
            google_sheet_id=os.getenv("GOOGLE_SHEET_ID", base.google_sheet_id),
        )
