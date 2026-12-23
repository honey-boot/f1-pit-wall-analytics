"""Project settings."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()  # reads the .env file

BASE_URL = "https://api.openf1.org/v1"
YEAR = 2025
RATE_LIMIT_SECONDS = 2.1   # free tier: 30 requests/minute

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

DB_NAME = os.getenv("DB_NAME", "f1_pit_wall")

# connection to the MySQL server (no database selected yet)
SERVER_URL = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
)

# connection to our project database
DB_URL = SERVER_URL.set(database=DB_NAME)