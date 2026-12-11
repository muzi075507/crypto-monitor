"""Crypto price monitor: fetch, record, print, alert.

Usage:
    python -m monitor.run          fetch latest prices, append to
                                   data/prices.csv, print table + alerts
    python -m monitor.run --show   print the latest saved prices from
                                   data/prices.csv (no network)

Coins come from coins.json, alert thresholds from thresholds.json.
Prices are market data for information only, not investment advice.
"""

import csv
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from monitor.alerts import check_thresholds  # noqa: E402
from monitor.prices import fetch_prices  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data", "prices.csv")
FIELDS = ["time_utc", "symbol", "name", "price_usd", "price_cny",
          "change_24h_pct"]


def load_json(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return json.load(f)


def append_prices(rows, timestamp):
    """Append rows to data/prices.csv (one row per coin per run)."""
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    write_header = (not os.path.exists(DATA_PATH)
                    or os.path.getsize(DATA_PATH) == 0)
    with open(DATA_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") if k != "time_utc" else timestamp
                             for k in FIELDS})
    return len(rows)


def latest_saved():
    """Read the newest saved row per symbol from data/prices.csv."""
    latest = {}
    if not os.path.exists(DATA_PATH):
        return latest
    with open(DATA_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            latest[row["symbol"]] = row
    return latest


def format_table(rows):
    lines = [f"{'币种':<6}{'美元价':>14}{'$24h涨跌':>10}{'人民币价':>14}",
             "-" * 44]
    for r in rows:
        change = r.get("change_24h_pct")
        change_s = f"{change:+.2f}%" if change is not None else "-"
        cny = r.get("price_cny")
        cny_s = f"¥{cny:,.2f}" if cny is not None else "-"
        lines.append(f"{r['symbol']:<6}${r['price_usd']:>13,.2f}"
                     f"{change_s:>10}{cny_s:>14}")
    return "\n".join(lines)


def cmd_fetch():
    coins = load_json("coins.json")
    thresholds = load_json("thresholds.json")
    thresholds.pop("_comment", None)
    rows = fetch_prices(coins)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    append_prices(rows, stamp)
    print(format_table(rows))
    alerts = check_thresholds(rows, thresholds)
    print()
    if alerts:
        print("提醒：")
        for a in alerts:
            print(f"  ! {a}")
    else:
        print("都在提醒价区间内，没有触发提醒。")
    return 0


def cmd_show():
    latest = latest_saved()
    if not latest:
        print("还没有保存过价格，先运行一次：python -m monitor.run")
        return 1
    rows = []
    for symbol, row in latest.items():
        rows.append({
            "symbol": symbol,
            "price_usd": float(row["price_usd"]),
            "price_cny": (float(row["price_cny"])
                          if row.get("price_cny") else None),
            "change_24h_pct": (float(row["change_24h_pct"])
                               if row.get("change_24h_pct") else None),
        })
    print(format_table(rows))
    return 0


def main(argv):
    if "--show" in argv:
        return cmd_show()
    return cmd_fetch()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
