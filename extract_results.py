"""Phase 2: download drivers and session results for every 2025 race."""
from api_client import get_data, save_raw
from clean_calendar import clean_meetings, clean_sessions
from config import RAW_DIR


def get_race_keys():
    """Return the session_key of every 2025 Race session."""
    meetings = clean_meetings()
    sessions = clean_sessions(set(meetings["meeting_key"]))
    races = sessions[sessions["session_name"] == "Race"]
    return [int(key) for key in races["session_key"]]


def fetch_if_missing(endpoint, session_key):
    """Download one endpoint for one race unless its backup already exists."""
    name = f"{endpoint}_{session_key}"
    if (RAW_DIR / f"{name}.json").exists():
        return True  # already downloaded, skip the API call

    data = get_data(endpoint, session_key=session_key)
    if data:
        save_raw(name, data)
        return True
    return False  # failed or empty, nothing saved so a rerun retries it


def extract_results():
    """Loop over all races and download drivers + session_result."""
    race_keys = get_race_keys()
    failed = []

    for number, session_key in enumerate(race_keys, start=1):
        print(f"[{number}/{len(race_keys)}] session_key={session_key}")
        for endpoint in ("drivers", "session_result"):
            if not fetch_if_missing(endpoint, session_key):
                failed.append((endpoint, session_key))

    print(f"\nDone. Races: {len(race_keys)}, failed downloads: {len(failed)}")
    for endpoint, session_key in failed:
        print("  FAILED:", endpoint, session_key)
    return failed


if __name__ == "__main__":
    extract_results()