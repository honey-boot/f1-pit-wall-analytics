"""Phase 2: load Teams, Drivers and Race_Results into MySQL."""
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from clean_results import clean_all
from config import DB_URL


def _nulls_as_none(df):
    """Turn missing values (NA / NaN) into None so MySQL stores NULL."""
    return df.astype(object).where(df.notna(), None)


def load_results():
    """Insert teams, drivers and race results (run after load_calendar)."""
    teams, drivers, results, _ = clean_all()

    engine = create_engine(DB_URL)
    try:
        with engine.begin() as conn:
            # parents first (teams, drivers), then the child (race_results)
            _nulls_as_none(teams).to_sql(
                "teams", conn, if_exists="append", index=False)
            _nulls_as_none(drivers).to_sql(
                "drivers", conn, if_exists="append", index=False)
            _nulls_as_none(results).to_sql(
                "race_results", conn, if_exists="append", index=False)
        print(f"Loaded {len(teams)} teams, {len(drivers)} drivers, "
              f"{len(results)} race results.")
    except SQLAlchemyError as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    load_results()