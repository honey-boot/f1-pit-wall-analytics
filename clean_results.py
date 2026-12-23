"""Phase 2: clean drivers and session results into Teams, Drivers, Race_Results."""
import json

import pandas as pd

from config import RAW_DIR

DRIVER_COLUMNS = ["driver_number", "full_name", "first_name",
                  "last_name", "name_acronym"]
RESULT_COLUMNS = ["session_key", "driver_number", "team_name", "position",
                  "number_of_laps", "gap_to_leader", "dnf", "dns", "dsq"]


def read_all(prefix):
    """Combine every raw file that starts with prefix into one DataFrame."""
    frames = []
    for path in sorted(RAW_DIR.glob(f"{prefix}_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        frames.append(pd.DataFrame(data))
    return pd.concat(frames, ignore_index=True)


def clean_teams(raw_drivers):
    """One row per team with its colour (latest colour wins)."""
    df = raw_drivers.dropna(subset=["team_name"]).sort_values("session_key")
    df = df.drop_duplicates(subset="team_name", keep="last")
    df["team_colour"] = df["team_colour"].astype("string").str.upper().str[:6]
    return df[["team_name", "team_colour"]].reset_index(drop=True)


def clean_drivers(raw_drivers, raw_results):
    """One row per driver who started at least one race."""
    started = raw_results[~raw_results["dns"].fillna(False).astype(bool)]
    started_numbers = set(started["driver_number"])

    df = raw_drivers[raw_drivers["driver_number"].isin(started_numbers)]
    df = df.sort_values("session_key")
    df = df.drop_duplicates(subset="driver_number", keep="last")
    df = df.dropna(subset=["full_name", "first_name", "last_name", "name_acronym"])
    return df[DRIVER_COLUMNS].sort_values("driver_number").reset_index(drop=True)


def _gap_to_text(value):
    """Gap can be a number (12.3) or text ('+1 LAP'); store both as text."""
    if value is None or pd.isna(value):
        return None
    return str(value)


def clean_race_results(raw_drivers, raw_results):
    """Merge results with the team each driver raced for in that race."""
    teams_per_race = raw_drivers[["session_key", "driver_number", "team_name"]]
    teams_per_race = teams_per_race.drop_duplicates(
        subset=["session_key", "driver_number"])

    df = raw_results.merge(teams_per_race,
                           on=["session_key", "driver_number"], how="left")
    df = df.drop_duplicates(subset=["session_key", "driver_number"])

    df["position"] = pd.to_numeric(df["position"], errors="coerce").astype("Int64")
    df["number_of_laps"] = pd.to_numeric(
        df["number_of_laps"], errors="coerce").astype("Int64")
    df["gap_to_leader"] = df["gap_to_leader"].apply(_gap_to_text)

    for flag in ("dnf", "dns", "dsq"):
        df[flag] = df[flag].fillna(False).astype(bool)

    return df[RESULT_COLUMNS].sort_values(
        ["session_key", "position"]).reset_index(drop=True)


def clean_all():
    """Return (teams, drivers, race_results) DataFrames."""
    raw_drivers = read_all("drivers")
    raw_results = read_all("session_result")
    teams = clean_teams(raw_drivers)
    drivers = clean_drivers(raw_drivers, raw_results)
    results = clean_race_results(raw_drivers, raw_results)
    return teams, drivers, results, raw_drivers


if __name__ == "__main__":
    teams, drivers, results, raw_drivers = clean_all()

    print("Teams:", len(teams))
    print(teams)
    print("\nDrivers:", len(drivers))
    print(drivers)
    print("\nRace results:", len(results))
    print(results.head(5))

    print("\nRaces covered:", results["session_key"].nunique())
    print("Results with missing team_name:", results["team_name"].isna().sum())
    print("Team names not in Teams table:",
          set(results["team_name"].dropna()) - set(teams["team_name"]))
    print("Driver numbers not in Drivers table:",
          set(results["driver_number"]) - set(drivers["driver_number"]))

    names_per_number = raw_drivers.groupby("driver_number")["full_name"].nunique()
    print("Numbers used by more than one name:",
          list(names_per_number[names_per_number > 1].index))

    print("\nDNF:", results["dnf"].sum(), " DNS:", results["dns"].sum(),
          " DSQ:", results["dsq"].sum())
    print("Missing position:", results["position"].isna().sum())
    print("\nDtypes:")
    print(results.dtypes)