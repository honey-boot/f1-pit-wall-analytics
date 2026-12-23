"""Phase 4: download weather readings for every 2025 race."""
from extract_results import fetch_if_missing, get_race_keys


def extract_weather():
    """Download the weather endpoint for all races (skips existing files)."""
    race_keys = get_race_keys()
    failed = []

    for number, session_key in enumerate(race_keys, start=1):
        print(f"[{number}/{len(race_keys)}] weather session_key={session_key}")
        if not fetch_if_missing("weather", session_key):
            failed.append(session_key)

    print(f"\nDone. Races: {len(race_keys)}, failed downloads: {len(failed)}")
    for session_key in failed:
        print("  FAILED: weather", session_key)
    return failed


if __name__ == "__main__":
    extract_weather()