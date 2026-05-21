from dataclasses import dataclass


@dataclass(frozen=True)
class DataSource:
    name: str
    asset_class: str
    role: str
    url: str
    cost: str = "free"
    env_vars: tuple[str, ...] = ()
    notes: str = ""


DATA_SOURCES: dict[str, DataSource] = {
    "yahoo": DataSource(
        "Yahoo Finance",
        "commodities/stocks/indices",
        "market_price",
        "https://finance.yahoo.com",
        notes="Free/easiest futures proxies: GC=F, SI=F, CL=F, HG=F, NG=F, ZC=F, ZW=F.",
    ),
    "stooq": DataSource("Stooq", "commodities/stocks/indices", "market_price", "https://stooq.com"),
    "fred": DataSource(
        "FRED",
        "macro/commodities",
        "macro_and_price_series",
        "https://fred.stlouisfed.org",
        env_vars=("FRED_API_KEY",),
        notes="DXY proxy, oil series, CPI, rates, GDP, industrial production.",
    ),
    "eia": DataSource(
        "EIA",
        "energy",
        "inventory_supply",
        "https://www.eia.gov",
        env_vars=("EIA_API_KEY",),
        notes="Crude inventories, gasoline stocks, natural gas storage, production.",
    ),
    "usda": DataSource(
        "USDA",
        "agriculture",
        "supply_demand",
        "https://www.usda.gov",
        notes="WASDE, crop progress, export inspections.",
    ),
    "gdelt": DataSource(
        "GDELT",
        "news/narrative",
        "global_news_sentiment",
        "https://www.gdeltproject.org",
        notes="Global news scraping, sentiment, and event tracking.",
    ),
    "noaa": DataSource(
        "NOAA",
        "weather/agriculture",
        "weather_climate",
        "https://www.noaa.gov",
        env_vars=("NOAA_API_KEY",),
        notes="Temperature, rainfall, drought indices.",
    ),
    "meteostat": DataSource("Meteostat", "weather", "historical_weather", "https://meteostat.net"),
    "worldbank": DataSource("World Bank", "macro", "global_macro", "https://data.worldbank.org"),
    "tradingeconomics": DataSource(
        "TradingEconomics",
        "macro",
        "macro_calendar",
        "https://tradingeconomics.com",
        "limited_free",
        ("TRADINGECONOMICS_API_KEY",),
    ),
    "baltic_dry": DataSource(
        "Baltic Dry Index",
        "shipping",
        "shipping_cost_proxy",
        "https://www.balticexchange.com",
    ),
    "marinetraffic": DataSource(
        "MarineTraffic",
        "shipping",
        "vessel_tracking",
        "https://www.marinetraffic.com",
        "limited_free",
        ("MARINETRAFFIC_API_KEY",),
    ),
    "google_trends": DataSource("Google Trends", "sentiment/search", "search_demand", "https://trends.google.com"),
    "reddit": DataSource("Reddit API", "sentiment", "retail_narrative", "https://www.reddit.com/dev/api"),
    "newsapi": DataSource(
        "NewsAPI",
        "news",
        "headlines",
        "https://newsapi.org",
        "free_tier",
        ("NEWSAPI_KEY",),
    ),
    "binance_futures": DataSource(
        "Binance Futures",
        "crypto",
        "ohlcv_funding_oi_orderbook",
        "https://binance.com",
        env_vars=("BINANCE_API_KEY", "BINANCE_SECRET_KEY"),
    ),
    "binance": DataSource("Binance Spot", "crypto", "ohlcv_trades_orderbook", "https://binance.com"),
    "bybit": DataSource("Bybit", "crypto", "ohlcv_funding_oi_orderbook", "https://bybit.com"),
    "okx": DataSource("OKX", "crypto", "ohlcv_funding_oi_orderbook", "https://www.okx.com"),
    "hyperliquid": DataSource("Hyperliquid", "crypto", "perp_market_data", "https://hyperliquid.xyz"),
    "coinalyze": DataSource("Coinalyze", "crypto", "open_interest", "https://coinalyze.net", "mostly_free"),
    "cryptodatadownload": DataSource(
        "CryptoDataDownload",
        "crypto",
        "historical_ohlcv",
        "https://www.cryptodatadownload.com",
    ),
    "dune": DataSource("Dune Analytics", "onchain", "onchain_queries", "https://dune.com", "free_tier", ("DUNE_API_KEY",)),
    "defillama": DataSource("DefiLlama", "onchain", "tvl_stablecoin_flows", "https://defillama.com"),
    "glassnode": DataSource("Glassnode", "onchain", "exchange_flows", "https://glassnode.com", "free_tier"),
    "arkham": DataSource("Arkham", "onchain", "wallet_tracking", "https://arkhamintelligence.com", "free_tier"),
    "csv": DataSource("Local CSV", "all", "operator_supplied_data", "local-file"),
    "synthetic": DataSource("Synthetic Smoke Data", "all", "software_validation_only", "local-generator"),
}


COMMODITY_MINIMUM_STACK = ("yahoo", "fred", "eia", "usda", "gdelt", "noaa")
CRYPTO_MINIMUM_STACK = ("binance_futures", "binance", "bybit", "okx", "hyperliquid")


def describe_provider(provider: str) -> str:
    source = DATA_SOURCES.get(provider)
    if not source:
        return f"{provider}: unknown provider"
    env = f" env={','.join(source.env_vars)}" if source.env_vars else ""
    return f"{provider}: {source.name} role={source.role} asset={source.asset_class} cost={source.cost}{env}"
