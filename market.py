"""
Market Price Information Module
---------------------------------
Retrieves commodity price records from the local price dataset
(data/market_prices.json). In a production deployment this module
would call a live market-price API or a government/NGO price feed;
here it is backed by a structured JSON file so the whole system can
be demonstrated and tested without external dependencies.
"""

import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "market_prices.json")


def _load():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_known_markets():
    data = _load()
    return sorted({row["market"] for row in data["prices"]})


def get_known_crops():
    data = _load()
    return sorted({row["crop"] for row in data["prices"]})


def lookup_price(crop: str, market: str = None):
    """
    Returns a list of matching price records for a crop, optionally
    filtered by market. Each record carries commodity, market, unit,
    currency, price and observation date -- satisfying the report's
    requirement that a price response never omit its context.
    """
    data = _load()
    currency = data.get("currency", "NGN")
    results = []
    for row in data["prices"]:
        if row["crop"] != crop:
            continue
        if market and row["market"].lower() != market.lower():
            continue
        results.append({**row, "currency": currency})
    return results
