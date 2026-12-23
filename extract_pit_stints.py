"""Phase 3: download pit stops and stints for every 2025 race."""
import json

from config import RAW_DIR
from extract_results import fetch_if_missing, get_race_keys


def extract_pit_stints():
    """Loop over all races and download pit + stints."""
    race_keys = get_race_keys()
    failed = []

    for number, session_key in enumerate(race_keys, start=1):
        print(f"[{number}/{len(race_keys)}] session_key={session_key}")
        for endpoint in ("pit", "stints"):
            if not fetch_if_missing(endpoint, session_key):
                failed.append((endpoint, session_key))

    print(f"\nDone. Races: {len(race_keys)}, failed downloads: {len(failed)}")
    for endpoint, session_key in failed:
        print("  FAILED:", endpoint, session_key)
    return failed


def coverage_report():
    """Show how many pit stops per race have no stop_duration."""
    total = missing = 0
    for path in sorted(RAW_DIR.glob("pit_*.json")):
        rows = json.loads(path.read_text(encoding="utf-8"))
        no_stop = sum(1 for row in rows if row.get("stop_duration") is None)
        total += len(rows)
        missing += no_stop
        print(f"{path.stem}: {len(rows)} stops, {no_stop} without stop_duration")
    print(f"\nSeason total: {total} stops, {missing} without stop_duration")


if __name__ == "__main__":
    extract_pit_stints()
    coverage_report()