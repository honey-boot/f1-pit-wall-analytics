"""Run the whole pipeline: API -> raw JSON -> clean -> MySQL."""
from create_tables import create_database, run_sql_file
from extract_calendar import extract_calendar
from extract_pit_stints import extract_pit_stints
from extract_results import extract_results
from extract_weather import extract_weather
from load_calendar import load_calendar
from load_pit_stints import load_pit_stints
from load_results import load_results
from load_weather import load_weather


def main():
    extract_calendar()                  # Phase 1 download
    extract_results()                   # Phase 2 download (skips existing files)
    extract_pit_stints()                # Phase 3 download (skips existing files)
    extract_weather()                   # Phase 4 download (skips existing files)
    create_database()
    run_sql_file("sql/schema.sql")      # all tables, fresh
    load_calendar()
    load_results()
    load_pit_stints()
    load_weather()


if __name__ == "__main__":
    main()