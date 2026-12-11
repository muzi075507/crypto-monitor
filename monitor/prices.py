"""Fetch crypto prices from CoinGecko's free public API (no key needed).

Endpoint: /simple/price with vs_currencies=usd,cny and 24h change.
Free tier allows roughly 10-30 calls per minute; one run an hour is
far below that.
"""

import json
import urllib.request

from monitor.http import get_json

API_URL = ("https://api.coingecko.com/api/v3/simple/price"
           "?ids={ids}&vs_currencies=usd,cny&include_24hr_change=true")
HEADERS = {"User-Agent": "crypto-monitor/1.0 (personal tracker)"}


def parse_price_payload(payload, coins):
    """Turn the CoinGecko response into a list of price rows.

    Each row: {coin_id, symbol, name, price_usd, price_cny,
    change_24h_pct}. Coins missing from the response are skipped.
    """
    rows = []
    for coin in coins:
        data = payload.get(coin["id"])
        if not data or "usd" not in data:
            continue
        rows.append({
            "coin_id": coin["id"],
            "symbol": coin["symbol"],
            "name": coin["name"],
            "price_usd": float(data["usd"]),
            "price_cny": float(data["cny"]) if "cny" in data else None,
            "change_24h_pct": (float(data["usd_24h_change"])
                               if "usd_24h_change" in data else None),
        })
    return rows


def fetch_prices(coins):
    ids = ",".join(c["id"] for c in coins)
    payload = get_json(API_URL.format(ids=ids), HEADERS)
    return parse_price_payload(payload, coins)
