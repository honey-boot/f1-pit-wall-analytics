"""Create the database and the Phase 1 tables."""
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from config import DB_NAME, DB_URL, SERVER_URL


def create_database():
    """Create the project database if it does not exist."""
    engine = create_engine(SERVER_URL)
    with engine.begin() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"))


def run_sql_file(path):
    """Run every statement in a .sql file."""
    engine = create_engine(DB_URL)
    statements = Path(path).read_text(encoding="utf-8").split(";")
    with engine.begin() as conn:
        for statement in statements:
            lines = [ln for ln in statement.splitlines()
                     if not ln.strip().startswith("--")]
            statement = "\n".join(lines).strip()
            if statement:
                conn.execute(text(statement))


if __name__ == "__main__":
    try:
        create_database()
        run_sql_file("sql/schema.sql")
        print("Database and tables created.")
    except SQLAlchemyError as error:
        print(f"Database error: {error}")