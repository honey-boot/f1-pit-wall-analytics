"""Phase 4: aggregate weather readings into one summary row per race."""
import pandas as pd

from clean_results import read_all
from extract_results import get_race_keys

WEATHER_COLUMNS = ["session_key", "avg_air_temp", "avg_track_temp",
                   "max_track_temp", "avg_humidity", "had_rain"]


def clean_weather(raw):
    """Turn ~1 reading per minute into one row per race."""
    df = raw.copy()
    for column in ("air_temperature", "track_temperature",
                   "humidity", "rainfall"):
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=["session_key"])
    df = df.drop_duplicates(subset=["session_key", "date"])

    summary = df.groupby("session_key").agg(
        avg_air_temp=("air_temperature", "mean"),
        avg_track_temp=("track_temperature", "mean"),
        max_track_temp=("track_temperature", "max"),
        avg_humidity=("humidity", "mean"),
        max_rainfall=("rainfall", "max"),
    ).reset_index()

    # True if any reading had rainfall > 0
    summary["had_rain"] = summary["max_rainfall"].fillna(0) > 0

    for column in ("avg_air_temp", "avg_track_temp",
                   "max_track_temp", "avg_humidity"):
        summary[column] = summary[column].round(1)

    return summary[WEATHER_COLUMNS]


def clean_weather_all():
    """Read every raw weather file and return the race summary."""
    return clean_weather(read_all("weather"))


if __name__ == "__main__":
    weather = clean_weather_all()
    print("Weather rows (one per race):", len(weather))
    print(weather.head(5))
    print("\nRaces with rain:", int(weather["had_rain"].sum()))
    print("Missing values per column:")
    print(weather.isna().sum())
    print("Session keys not in race list:",
          set(weather["session_key"]) - set(get_race_keys()))
    print("Track temp range:", weather["avg_track_temp"].min(), "to",
          weather["avg_track_temp"].max())
    print("\nDtypes:")
    print(weather.dtypes)