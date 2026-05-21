import unittest

from ultimate_os.cli import main
from ultimate_os.config import Config
from ultimate_os.models import RunContext
from ultimate_os.backtest import run


class SmokeTests(unittest.TestCase):
    def test_check_mode(self):
        self.assertEqual(main(["--mode", "check"]), 0)

    def test_backtest_smoke(self):
        ctx = RunContext("BACK", ["BTCUSD", "ETHUSD", "SOLUSD"], ["relative_extremes"], list(Config().provider_order))
        result = run(ctx, Config())
        self.assertIn("metrics", result)
        self.assertIn("provider_errors", result)


if __name__ == "__main__":
    unittest.main()
