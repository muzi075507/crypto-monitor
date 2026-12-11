"""Check current prices against the user's alert thresholds.

thresholds.json maps a symbol to {"high": ..., "low": ...} in USD.
A price above high or below low produces one alert line. No alerts
means everything is inside its range.
"""


def check_thresholds(rows, thresholds):
    """Return a list of alert strings for rows outside their thresholds."""
    alerts = []
    for row in rows:
        rule = thresholds.get(row["symbol"])
        if not rule:
            continue
        price = row["price_usd"]
        if rule.get("high") is not None and price >= rule["high"]:
            alerts.append(
                f"{row['symbol']} ${price:,.2f} 高于提醒价 "
                f"${rule['high']:,.2f}")
        elif rule.get("low") is not None and price <= rule["low"]:
            alerts.append(
                f"{row['symbol']} ${price:,.2f} 低于提醒价 "
                f"${rule['low']:,.2f}")
    return alerts
