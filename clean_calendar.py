"""Phase 1: clean raw meetings and sessions into tidy DataFrames."""
import json

import pandas as pd

from config import RAW_DIR

MEETING_COLUMNS = [
    "meeting_key", "meeting_name", "country_name", "country_code",
    "location", "circuit_short_name", "circuit_type", "date_start", "year",
]
SESSION_COLUMNS = [
    "session_key", "meeting_key", "session_name", "session_type",
    "date_start", "date_end", "is_cancelled",
]


def read_raw(name):
    """Read a raw JSON backup into a DataFrame."""
    path = RAW_DIR / f"{name}.json"
    return pd.DataFrame(json.loads(path.read_text(encoding="utf-8")))


def to_naive_utc(series):
    """Convert date text to datetime (UTC, no timezone) for MySQL DATETIME."""
    return pd.to_datetime(series, utc=True, errors="coerce").dt.tz_localize(None)


def clean_meetings():
    """Return cleaned meetings (testing removed, dates converted)."""
    df = read_raw("meetings")

    # remove pre-season testing
    df = df[~df["meeting_name"].str.contains("Testing", case=False, na=False)]

    df["date_start"] = to_naive_utc(df["date_start"])
    df = df.drop_duplicates(subset="meeting_key")
    df = df[MEETING_COLUMNS].sort_values("date_start")
    return df.reset_index(drop=True)


def clean_sessions(valid_meeting_keys):
    """Return cleaned sessions that belong to the kept meetings."""
    df = read_raw("sessions")

    # keep only sessions of real Grand Prix weekends
    df = df[df["meeting_key"].isin(valid_meeting_keys)]

    df["date_start"] = to_naive_utc(df["date_start"])
    df["date_end"] = to_naive_utc(df["date_end"])
    df["is_cancelled"] = df["is_cancelled"].fillna(False).astype(bool)
    df = df.drop_duplicates(subset="session_key")
    df = df[SESSION_COLUMNS].sort_values("date_start")
    return df.reset_index(drop=True)


if __name__ == "__main__":
    meetings = clean_meetings()
    sessions = clean_sessions(set(meetings["meeting_key"]))

    print("Clean meetings:", len(meetings))
    print("Clean sessions:", len(sessions))
    print("\nMeetings sample:")
    print(meetings.head(3))
    print("\nSessions sample:")
    print(sessions.head(3))
    print("\nDtypes:")
    print(meetings.dtypes)
    print("\nMissing values in meetings:")
    print(meetings.isna().sum())
    print("\nRace sessions:", (sessions["session_name"] == "Race").sum())