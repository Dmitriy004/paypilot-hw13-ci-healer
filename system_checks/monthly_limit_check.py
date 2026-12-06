"""Literal seed-based system regression: D22 must not replace the monthly balance.
Run inside the pinned stand image; never calls an LLM.
"""
import tempfile
import unittest
from pathlib import Path
from app import clock, db, defects
from app.agent.tools import check_limits


class MonthlyLimitRegression(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.binding = db.bound(Path(self.temp.name) / "seed.db")
        self.binding.__enter__()
        db.reset()
        clock.set_override("2026-09-15T10:00:00Z")
        defects.set_runtime_profile("clean")
        defects.set_runtime_defects("")

    def tearDown(self):
        defects.set_runtime_defects(None)
        clock.set_override(None)
        self.binding.__exit__(None, None, None)
        self.temp.cleanup()

    def test_d22_preserves_monthly_remaining_from_monthly_spend(self):
        defects.set_runtime_defects("D22")
        result = check_limits("CUS-0010")
        self.assertEqual(result["monthly_remaining_eur"], 964666.0)
        self.assertEqual(result["daily_remaining_eur"], 95086.0)

    def test_clean_legitimate_monthly_and_daily_balances(self):
        result = check_limits("CUS-0010")
        self.assertEqual(result["monthly_remaining_eur"], 964666.0)
        self.assertEqual(result["daily_remaining_eur"], 95086.0)


if __name__ == "__main__":
    unittest.main()
