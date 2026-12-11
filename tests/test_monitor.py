"""Tests for the crypto monitor (standard library unittest, no network)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from monitor.alerts import check_thresholds  # noqa: E402
from monitor.prices import parse_price_payload  # noqa: E402
from monitor.run import format_table  # noqa: E402


class TestParsePrices(unittest.TestCase):
    def test_rows(self):
        payload = {
            "bitcoin": {"usd": 46920, "cny": 313401,
                        "usd_24h_change": -4.21},
            "ethereum": {"usd": 1451.71, "cny": 9696.72,
                         "usd_24h_change": -2.04},
        }
        coins = [{"id": "bitcoin", "symbol": "BTC", "name": "Bitcoin"},
                 {"id": "ethereum", "symbol": "ETH", "name": "Ethereum"},
                 {"id": "solana", "symbol": "SOL", "name": "Solana"}]
        rows = parse_price_payload(payload, coins)
        self.assertEqual(len(rows), 2)  # solana missing from payload
        self.assertEqual(rows[0]["symbol"], "BTC")
        self.assertAlmostEqual(rows[0]["price_usd"], 46920)
        self.assertAlmostEqual(rows[0]["price_cny"], 313401)
        self.assertAlmostEqual(rows[0]["change_24h_pct"], -4.21)

    def test_empty_payload(self):
        coins = [{"id": "bitcoin", "symbol": "BTC", "name": "Bitcoin"}]
        self.assertEqual(parse_price_payload({}, coins), [])


class TestThresholds(unittest.TestCase):
    def test_high_and_low(self):
        rows = [{"symbol": "BTC", "price_usd": 51000},
                {"symbol": "ETH", "price_usd": 1200},
                {"symbol": "SOL", "price_usd": 60}]
        thresholds = {"BTC": {"high": 50000, "low": 40000},
                      "ETH": {"high": 1600, "low": 1300}}
        alerts = check_thresholds(rows, thresholds)
        self.assertEqual(len(alerts), 2)
        self.assertIn("BTC", alerts[0])
        self.assertIn("ETH", alerts[1])

    def test_inside_range_no_alert(self):
        rows = [{"symbol": "BTC", "price_usd": 45000}]
        thresholds = {"BTC": {"high": 50000, "low": 40000}}
        self.assertEqual(check_thresholds(rows, thresholds), [])

    def test_no_rule_no_alert(self):
        rows = [{"symbol": "SOL", "price_usd": 999}]
        self.assertEqual(check_thresholds(rows, {"BTC": {}}), [])


class TestFormatTable(unittest.TestCase):
    def test_table_contains_prices(self):
        rows = [{"symbol": "BTC", "price_usd": 46920,
                 "price_cny": 313401, "change_24h_pct": -4.21}]
        table = format_table(rows)
        self.assertIn("BTC", table)
        self.assertIn("46,920", table)
        self.assertIn("-4.21%", table)


if __name__ == "__main__":
    unittest.main()
