import requests
import re
import os
import time
from dotenv import load_dotenv

load_dotenv()

STEAM_API_KEY = os.getenv("STEAM_API_KEY")


def resolve_steam_id(profile_url: str) -> str:
    profile_url = profile_url.rstrip("/")

    match = re.search(r"/profiles/(\d{17})", profile_url)
    if match:
        return match.group(1)

    match = re.search(r"/id/([^/]+)", profile_url)
    if match:
        vanity = match.group(1)

        if not STEAM_API_KEY:
            raise ValueError("Lipseste STEAM_API_KEY in fisierul .env")

        url = "https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/"
        params = {
            "key": STEAM_API_KEY,
            "vanityurl": vanity
        }

        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()

        data = resp.json()

        if data["response"]["success"] == 1:
            return data["response"]["steamid"]

        raise ValueError(f"Profil invalid sau privat: {vanity}")

    raise ValueError("URL de Steam invalid.")


def get_cs2_inventory(steam_id: str) -> list:
    app_id = 730
    context_id = 2

    url = f"https://steamcommunity.com/inventory/{steam_id}/{app_id}/{context_id}"

    params = {
        "l": "english",
        "count": 1000
    }

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    resp = requests.get(url, params=params, headers=headers, timeout=30)

    if resp.status_code == 429:
        print("Steam a dat 429 Too Many Requests.")
        print("Astept 30 secunde si incerc din nou...")
        time.sleep(30)

        resp = requests.get(url, params=params, headers=headers, timeout=30)

    if resp.status_code != 200:
        raise Exception(f"Nu pot citi inventarul. Status code: {resp.status_code}")

    data = resp.json()

    if not data.get("success"):
        raise ValueError("Inventar privat sau profil inexistent.")

    descriptions = {}

    for d in data.get("descriptions", []):
        key = (d["classid"], d["instanceid"])
        descriptions[key] = d

    items = []

    for asset in data.get("assets", []):
        key = (asset["classid"], asset["instanceid"])
        desc = descriptions.get(key, {})

        if not desc.get("marketable", 0):
            continue

        items.append({
            "name": desc.get("market_hash_name", "Unknown"),
            "type": desc.get("type", ""),
            "amount": int(asset.get("amount", 1))
        })

    return items