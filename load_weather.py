"""Phase 4: load the race weather summary into MySQL."""
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from clean_weather import clean_weather_all
from config import DB_URL
from load_results import _nulls_as_none


def load_weather():
    """Insert one weather row per race (run after load_calendar)."""
    weather = clean_weather_all()

    engine = create_engine(DB_URL)
    try:
        with engine.begin() as conn:
            _nulls_as_none(weather).to_sql(
                "race_weather", conn, if_exists="append", index=False)
        print(f"Loaded {len(weather)} race weather rows.")
    except SQLAlchemyError as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    load_weather()