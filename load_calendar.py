"""Phase 1: load cleaned meetings and sessions into MySQL."""
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from clean_calendar import clean_meetings, clean_sessions
from config import DB_URL


def load_calendar():
    """Clean the raw data and insert it (run after sql/schema.sql)."""
    meetings = clean_meetings()
    sessions = clean_sessions(set(meetings["meeting_key"]))

    engine = create_engine(DB_URL)
    try:
        with engine.begin() as conn:
            # parent table first, then child table
            meetings.to_sql("meetings", conn, if_exists="append", index=False)
            sessions.to_sql("sessions", conn, if_exists="append", index=False)
        print(f"Loaded {len(meetings)} meetings and {len(sessions)} sessions.")
    except SQLAlchemyError as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    load_calendar()