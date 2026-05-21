# Ultimate Trading OS

Python-first multi-asset trading operating system for crypto, stocks, crypto equities, and commodities.

This build combines the prior `final def`, `CTOS-v1-ARCHIVE`, and `CQTOS-v1-PROD` operating-system patterns:

- Four operating modes: `BACK`, `FWD-M`, `FWD-A`, `LIVE`
- Large named universes: `crypto_top50`, `stocks_500`, `commodities_expanded`, `all_major`
- Strict live alpha-proof gate before real execution
- Audit-block reports with execution realism, data provenance, statistical validity, and plain-English verdict
- Config-first credentials with environment fallback
- Provider fallback routing with CI-safe behavior
- Backtest and forward paths kept aligned through the same strategy registry and risk engine
- External messaging and automated execution disabled unless explicitly requested

Start here:

```powershell
cd 'C:\Users\mynam\Documents\Codex\2026-05-21\do-you-still-remember-everything-aboutr\ULTIMATE_TRADING_OS'
& 'C:\Users\mynam\AppData\Local\Programs\Python\Python314\python.exe' main.py --mode check
```

Read `USERMANUAL.md` for the full command cookbook.
