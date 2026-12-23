"""Phase 3: clean pit stops and stints."""
import pandas as pd

from clean_results import clean_all, read_all

PIT_COLUMNS = ["session_key", "driver_number", "lap_number",
               "pit_duration", "stop_duration"]
STINT_COLUMNS = ["session_key", "driver_number", "stint_number", "compound",
                 "lap_start", "lap_end", "tyre_age_at_start"]
MAX_PIT_DURATION = 999.999   # DECIMAL(6,3)
MAX_STOP_DURATION = 999.99   # DECIMAL(5,2)


def clean_pit_stops(raw):
    """One row per pit stop with numeric durations that fit the table."""
    df = raw.copy()
    df["pit_duration"] = pd.to_numeric(df["pit_duration"], errors="coerce")
    df["stop_duration"] = pd.to_numeric(df["stop_duration"], errors="coerce")
    df["lap_number"] = pd.to_numeric(df["lap_number"], errors="coerce")

    df = df.dropna(subset=["session_key", "driver_number", "lap_number"])
    df = df.drop_duplicates(
        subset=["session_key", "driver_number", "lap_number", "date"])

    # values that would not fit the DECIMAL columns become NULL
    too_long_pit = (df["pit_duration"] > MAX_PIT_DURATION).sum()
    too_long_stop = (df["stop_duration"] > MAX_STOP_DURATION).sum()
    print(f"Out-of-range pit_duration: {too_long_pit}, "
          f"stop_duration: {too_long_stop}")
    df["pit_duration"] = df["pit_duration"].where(
        df["pit_duration"] <= MAX_PIT_DURATION).round(3)
    df["stop_duration"] = df["stop_duration"].where(
        df["stop_duration"] <= MAX_STOP_DURATION).round(2)

    df["lap_number"] = df["lap_number"].astype("Int64")
    df = df.sort_values(["session_key", "date"])
    return df[PIT_COLUMNS].reset_index(drop=True)


def clean_stints(raw):
    """One row per (race, driver, stint) with a tidy compound name."""
    df = raw.copy()
    for column in ("stint_number", "lap_start", "lap_end", "tyre_age_at_start"):
        df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")

    df["compound"] = df["compound"].astype("string").str.strip().str.upper()
    unknown = df["compound"].isin(["UNKNOWN", "TEST_UNKNOWN", ""])
    df.loc[unknown, "compound"] = pd.NA

    df = df.dropna(subset=["session_key", "driver_number", "stint_number"])
    df = df.drop_duplicates(
        subset=["session_key", "driver_number", "stint_number"])

    invalid = (df["lap_end"] < df["lap_start"]).fillna(False)
    print(f"Stints dropped (lap_end before lap_start): {invalid.sum()}")
    df = df[~invalid]

    df = df.sort_values(["session_key", "driver_number", "stint_number"])
    return df[STINT_COLUMNS].reset_index(drop=True)


def clean_pit_all():
    """Return (pit_stops, stints) DataFrames."""
    pit_stops = clean_pit_stops(read_all("pit"))
    stints = clean_stints(read_all("stints"))
    return pit_stops, stints


if __name__ == "__main__":
    pit_stops, stints = clean_pit_all()
    _, drivers, _, _ = clean_all()
    known = set(drivers["driver_number"])

    print("\nPit stops:", len(pit_stops), " Stints:", len(stints))
    print("Races with pit stops:", pit_stops["session_key"].nunique(),
          " Races with stints:", stints["session_key"].nunique())
    print("\nPit stops sample:")
    print(pit_stops.head(3))
    print("\nStints sample:")
    print(stints.head(3))

    print("\nMissing stop_duration:", pit_stops["stop_duration"].isna().sum())
    print("Missing pit_duration:", pit_stops["pit_duration"].isna().sum())
    print("Pit stops: driver numbers not in Drivers table:",
          set(pit_stops["driver_number"]) - known)
    print("Stints: driver numbers not in Drivers table:",
          set(stints["driver_number"]) - known)

    print("\nCompound counts:")
    print(stints["compound"].value_counts(dropna=False))
    print("Stints with lap_end < lap_start:",
          (stints["lap_end"] < stints["lap_start"]).sum())
    print("Stints with missing lap_start/lap_end:",
          stints["lap_start"].isna().sum(), "/", stints["lap_end"].isna().sum())

    print("\nPit dtypes:")
    print(pit_stops.dtypes)
    print("\nStint dtypes:")
    print(stints.dtypes)