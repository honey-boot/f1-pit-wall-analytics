"""Phase 3: load pit stops and stints into MySQL."""
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from clean_pit_stints import clean_pit_all
from config import DB_URL
from load_results import _nulls_as_none


def load_pit_stints():
    """Insert pit stops and stints (run after load_results)."""
    pit_stops, stints = clean_pit_all()

    engine = create_engine(DB_URL)
    try:
        with engine.begin() as conn:
            _nulls_as_none(pit_stops).to_sql(
                "pit_stops", conn, if_exists="append", index=False)
            _nulls_as_none(stints).to_sql(
                "stints", conn, if_exists="append", index=False)
        print(f"Loaded {len(pit_stops)} pit stops and {len(stints)} stints.")
    except SQLAlchemyError as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    load_pit_stints()