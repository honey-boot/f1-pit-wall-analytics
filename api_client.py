"""Helper functions to call OpenF1 and save raw JSON backups."""
import json
import time

import requests

from config import BASE_URL, RATE_LIMIT_SECONDS, RAW_DIR


def get_data(endpoint, **params):
    """Call one OpenF1 endpoint and return the JSON list ([] if it fails)."""
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as error:
        print(f"Failed: {endpoint} {params} -> {error}")
        return []
    finally:
        time.sleep(RATE_LIMIT_SECONDS)


def save_raw(name, data):
    """Save raw JSON to data/raw/<name>.json as a backup."""
    path = RAW_DIR / f"{name}.json"
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Saved {len(data)} records -> {path}")