import requests
import re

def curata_pret(text):
    if not text:
        return None

    text = text.replace("$", "").strip()

    # format US: 1,234.56
    text = text.replace(",", "")

    try:
        return float(text)
    except:
        return None


def get_price(item_name: str) -> float | None:
    url = "https://steamcommunity.com/market/priceoverview/"

    params = {
        "appid": 730,
        "currency": 1,
        "market_hash_name": item_name
    }

    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()

        data = resp.json()

        if not data.get("success"):
            return None

        if "lowest_price" in data:
            return curata_pret(data["lowest_price"])

        if "median_price" in data:
            return curata_pret(data["median_price"])

        return None

    except Exception as e:
        print(f"Eroare Steam Market pentru {item_name}: {e}")
        return None