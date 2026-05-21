# Ultimate Trading OS User Manual

This is the operator manual for the new multi-asset OS built from the older crypto, commodity, and forward-routing systems.

The main rule: a clean run is not proof of alpha. A clean run only proves the software path executed. Real trust requires real data, realistic execution, out-of-sample validation, Monte Carlo stress, and forward paper evidence.

## Folder

```powershell
cd 'C:\Users\mynam\Documents\Codex\2026-05-21\do-you-still-remember-everything-aboutr\ULTIMATE_TRADING_OS'
```

## Python

Preferred Python:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode check
```

Bundled fallback Python, if needed:

```powershell
& 'C:\Users\mynam\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' main.py --mode check
```

## Modes

`BACK` validates on historical data.

`FWD-M` creates a signal/order plan for human approval.

`FWD-A` creates an automated-forward order plan, but actual broker submission still requires explicit `--submit-orders` and broker wiring.

`LIVE` is blocked by default until alpha proof and operator review pass.

## First Commands

Health check:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode check
```

Synthetic infrastructure smoke backtest using the default 50-crypto universe:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies all --write-report
```

Backtests support date controls:

- `--start YYYY-MM-DD`
- `--end YYYY-MM-DD`
- `--horizon 1y|3y|5y|10y|20y`
- `--rows N`
- `--scan-profile fast|full`
- `--warmup-rows N`

For CSV or real connectors, the date range filters the loaded data. For synthetic smoke data, `--start` sets the generated candle start timestamp and `--rows` controls the candle count.

`--scan-profile fast` is the default. It keeps the same requested dates, universe, providers, strategies, and row target in the report, but evaluates signals on the trailing warmup bars needed by the current strategy modules so huge scans do not waste time. Use `--scan-profile full` only when you explicitly want every requested row materialized locally.

Long-history research should normally use 10 to 20 years where the provider and asset history allow it:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --providers binance_futures,binance,bybit,okx,hyperliquid,synthetic --strategies all --write-report
```

Maximum long-history research preset:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --providers binance_futures,binance,bybit,okx,hyperliquid,synthetic --strategies all --write-report
```

Manual forward plan:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode FWD-M --symbols BTCUSD,ETHUSD,SOLUSD --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies adaptive_basis_mr,relative_extremes
```

Automated-forward dry plan:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode FWD-A --symbols BTCUSD,ETHUSD --strategies liquidation_cascade,crypto_relative_value
```

LIVE gate check, expected to reject:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode LIVE --symbols BTCUSD,ETHUSD --strategies adaptive_basis_mr
```

## Asset Universes

The OS no longer defaults to a tiny three-symbol test list. Named universes are built in:

- `crypto_top50`: 50 major crypto assets covering BTC, ETH, XRP, BNB, SOL, stables, large L1s, DeFi, AI, meme/liquidity names, and current high-liquidity majors.
- `stocks_500`: 500+ broad relevant equities, centered on S&P 500-style U.S. large caps plus major global, ADR, growth, bank, energy, tech, and liquid trading names.
- `commodities_expanded`: metals, energy, grains, softs, livestock, commodity ETFs, and commodity index proxies.
- `all_major`: combines crypto, stocks, and commodities into one broad research universe.

Run the full crypto universe:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies all --write-report
```

Run the broad stock universe:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe stocks_500 --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --providers yahoo,fred,gdelt,synthetic --strategies pca_factor_neutral,narrative_momentum --write-report
```

Run the expanded commodity universe:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe commodities_expanded --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --providers yahoo,fred,eia,usda,gdelt,noaa,synthetic --strategies relative_extremes,supply_demand_drift,narrative_momentum --write-report
```

Run everything broad:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe all_major --start 2020-01-01 --end 2024-12-31 --rows 250000 --strategies relative_extremes,narrative_momentum --write-report
```

Crypto universe examples include:

```text
BTCUSD ETHUSD XRPUSD BNBUSD SOLUSD USDTUSD USDCUSD DOGEUSD ADAUSD TRXUSD LINKUSD AVAXUSD SUIUSD XLMUSD TONUSD BCHUSD HBARUSD LTCUSD DOTUSD UNIUSD
```

Commodity universe examples include:

```text
Gold, silver, platinum, palladium, copper, crude oil, Brent, natural gas, gasoline, heating oil, corn, wheat, KC wheat, soybeans, soybean meal, soybean oil, cotton, sugar, coffee, cocoa, orange juice, live cattle, lean hogs, feeder cattle, commodity ETFs, and commodity index proxies.
```

The full lists live in `ultimate_os\universe.py`.

## Strategies

Available strategy ids:

- `adaptive_basis_mr`
- `kalman_spread`
- `liquidity_vacuum`
- `liquidation_cascade`
- `narrative_momentum`
- `pca_factor_neutral`
- `relative_extremes`
- `crypto_relative_value`
- `supply_demand_drift`

## Strategy Examples

Basis mean reversion:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --symbols BTCUSD,ETHUSD,SOLUSD --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies adaptive_basis_mr --write-report
```

Dynamic spread:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --symbols BTCUSD,ETHUSD --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies kalman_spread --write-report
```

Liquidation cascade forward dry plan:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode FWD-A --symbols BTCUSD,ETHUSD --strategies liquidation_cascade
```

Liquidity vacuum forward dry plan:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode FWD-A --symbols BTCUSD,ETHUSD --strategies liquidity_vacuum
```

Narrative momentum:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --symbols SOLUSD,ETHUSD,BTCUSD --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies narrative_momentum --write-report
```

PCA/factor-neutral research:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --symbols BTCUSD,ETHUSD,SOLUSD,XRPUSD,ADAUSD,DOGEUSD --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies pca_factor_neutral --write-report
```

Relative extremes across crypto or commodities:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --symbols GLD,SLV,USO,UNG --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --strategies relative_extremes --write-report
```

Supply/demand drift:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --symbols BTCUSD,ETHUSD,GLD,USO --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --strategies supply_demand_drift --write-report
```

Crypto relative value:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode FWD-A --symbols BTCUSD,ETHUSD,SOLUSD --strategies crypto_relative_value
```

## CSV Data

CSV columns:

```text
ts,symbol,open,high,low,close,volume,funding_rate,open_interest,bid_ask_spread_bps
```

Run from CSV:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --data-path '.\data\market.csv' --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --providers csv,synthetic --symbols BTCUSD,ETHUSD --strategies all --write-report
```

Disable synthetic fallback:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --data-path '.\data\market.csv' --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --providers csv --no-synthetic --symbols BTCUSD,ETHUSD --strategies all --write-report
```

## Provider Policy

Default provider order:

```text
csv -> yahoo -> fred -> eia -> usda -> gdelt -> noaa -> binance_futures -> binance -> bybit -> okx -> hyperliquid -> alpaca -> tiingo -> synthetic
```

GitHub-hosted CI should avoid blocked exchange endpoints unless explicitly allowed. The OS keeps this rule from the prior CQTOS work.

Synthetic data is for smoke testing only. It is not proof of edge.

## Commodity Data Stack

Minimum viable commodity stack:

```text
Yahoo Finance -> FRED -> EIA -> USDA -> GDELT -> NOAA
```

Market price sources:

- Yahoo Finance: free futures proxies such as `GC=F`, `SI=F`, `CL=F`, `HG=F`, `NG=F`, `ZC=F`, `ZW=F`
- Stooq: free historical market data
- FRED: macro and some commodity series

Inventory and supply sources:

- EIA: crude inventories, gasoline stocks, natural gas storage, production
- USDA: WASDE, crop progress, export inspections

Macro sources:

- FRED: CPI, rates, GDP, industrial production, DXY proxy series
- World Bank: global macro indicators
- TradingEconomics: limited free macro/calendar data

News and narrative sources:

- GDELT: global news, sentiment, events
- NewsAPI: financial headlines free tier
- RSS feeds: Reuters, Bloomberg limited, CNBC

Weather and climate sources:

- NOAA: rainfall, temperature, drought indices
- Meteostat: historical weather
- NASA EarthData: satellite climate and crop signals

Shipping and search/sentiment sources:

- Baltic Dry Index: shipping cost proxy
- MarineTraffic: vessel tracking
- Google Trends: search-demand spikes
- Reddit API and Twitter/X API: narrative acceleration

Commodity run with the minimum stack declared:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe commodities_expanded --horizon 20y --rows 600000 --scan-profile fast --warmup-rows 1200 --providers yahoo,fred,eia,usda,gdelt,noaa,synthetic --strategies relative_extremes,supply_demand_drift,narrative_momentum --write-report
```

## Crypto Data Stack

Minimum viable crypto market stack:

```text
Binance Futures -> Binance Spot -> Bybit -> OKX -> Hyperliquid
```

Crypto market data:

- Binance API
- Bybit API
- OKX API
- Hyperliquid API
- Data types: OHLCV, funding rates, open interest, trades, order books
- Tools: `ccxt`, `python-binance`

Historical OHLCV:

- Binance Klines API
- CryptoDataDownload
- Kaggle datasets

Funding rate data:

- Binance Futures API
- Bybit API
- Hyperliquid API

Open interest data:

- Binance Futures
- Coinalyze
- Hyperliquid

On-chain data:

- Dune Analytics
- DefiLlama
- Glassnode free tier
- Arkham free features

Backtesting and visualization libraries:

- `pandas`
- `numpy`
- `vectorbt`
- `backtesting.py`
- `numba`
- `matplotlib`
- `plotly`

Crypto run with the minimum stack declared:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --providers binance_futures,binance,bybit,okx,hyperliquid,synthetic --strategies adaptive_basis_mr,kalman_spread,relative_extremes,crypto_relative_value --write-report
```

## Credentials

Use environment variables first:

```powershell
$env:TIINGO_API_KEY='your_key'
$env:ALPACA_API_KEY='your_key'
$env:ALPACA_SECRET_KEY='your_secret'
$env:BINANCE_API_KEY='your_key'
$env:BINANCE_SECRET_KEY='your_secret'
$env:FRED_API_KEY='your_key'
$env:EIA_API_KEY='your_key'
$env:NOAA_API_KEY='your_key'
$env:NEWSAPI_KEY='your_key'
$env:DUNE_API_KEY='your_key'
$env:TELEGRAM_BOT_TOKEN='your_token'
$env:TELEGRAM_CHAT_ID='your_chat_id'
```

Telegram and broker submission are opt-in. Credentials alone do not mean the bot should send messages or place orders.

## Telegram Bot

The OS includes a root-level `telegram_bot.py` that can receive and send basically anything trading-related from the OS:

- full backtest reports
- forward order plans
- signal summaries
- fill/order summaries
- provider error logs
- live-gate failures
- plain-English verdicts

Telegram is explicit opt-in. A trading run will not send anything unless `--telegram` is passed.

Dry-run Telegram delivery without network:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' telegram_bot.py --test --dry-run
```

Send a real Telegram test message:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' telegram_bot.py --test
```

Run a backtest and send the report to Telegram:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies all --write-report --telegram
```

Run a backtest and test Telegram formatting without sending:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies all --write-report --telegram --telegram-dry-run
```

Send the latest already-written report:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' telegram_bot.py --send-latest
```

Send the latest report as a dry run:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' telegram_bot.py --send-latest --dry-run
```

Send a custom operator message:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' telegram_bot.py --message 'Manual operator note: system paused for review.'
```

## Report Format

Reports preserve the previous audit-block style:

- `RUN AUDIT`
- `RUN CONFIGURATION`
- `DATA SOURCE STACK AUDIT`
- `SYMBOL DATA DETAIL`
- `REGIME AUDIT`
- `SIGNAL INTENT DETAIL`
- `ORDER / FILL DETAIL`
- `ACCOUNTING INTEGRITY AUDIT`
- `EXECUTION REALISM AUDIT`
- `STATISTICAL VALIDITY`
- `PROVIDER ERROR LOG`
- `ALPHA PROOF GATE`
- `QUANT VERDICT FLAGS`
- `REALISM VERDICT DETAIL`
- `PLAIN ENGLISH SUMMARY`

The latest report is written here when `--write-report` is used:

```text
outputs\reports\latest_report.txt
```

## Live Rules

Do not use `LIVE` until all are true:

- OOS Sharpe above 1.5 on at least 200 trades
- Max drawdown under 12%
- Win rate above 50% and average win greater than 1.2x average loss
- 2x slippage stress remains positive EV
- No trade can lose more than 3% of the portfolio
- 3 months forward paper trading with Sharpe above 1.0
- Parameters stable across at least two OOS rolling windows
- Correlation with other live strategies below 0.4

## Validation

Syntax check:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' -m compileall .
```

Unit tests:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' -m unittest discover -s tests -v
```

Smoke run with report:

```powershell
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode BACK --universe crypto_top50 --horizon 10y --rows 300000 --scan-profile fast --warmup-rows 1200 --strategies all --write-report
```

## Blunt Operator Notes

If the report says `QUESTIONABLE BACKTEST: YES`, that is not a failure of the report. It is the system refusing to pretend a smoke run is alpha evidence.

If provider errors appear, read the `PROVIDER ERROR LOG`. Missing keys, HTTP 429, blocked exchange endpoints, and CI-provider restrictions are operational issues, not strategy proof.

If a strategy produces no trades, do not tune it blindly. First check whether the mode allows it, whether the universe is structurally valid, and whether the regime gate was off.



