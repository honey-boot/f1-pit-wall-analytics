"""Phase 1: download meetings and sessions for 2025."""
from api_client import get_data, save_raw
from config import YEAR


def extract_calendar():
    """Download meetings and sessions and save raw JSON backups."""
    meetings = get_data("meetings", year=YEAR)
    save_raw("meetings", meetings)

    sessions = get_data("sessions", year=YEAR)
    save_raw("sessions", sessions)
    return meetings, sessions


if __name__ == "__main__":
    meetings, sessions = extract_calendar()
    print("Meetings:", len(meetings))
    print("Sessions:", len(sessions))