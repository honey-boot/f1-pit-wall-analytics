# Pit Wall Analytics: Decoding Formula 1 Race Strategy with the OpenF1 API

End-to-end analytics project for the complete 2025 Formula 1 season.
Data is collected from the free OpenF1 API, cleaned with Pandas, stored in a
MySQL database and explored through a Streamlit dashboard.

**Pipeline:** OpenF1 API -> raw JSON backup -> Pandas cleaning -> MySQL -> Streamlit

## Project objectives
- Race exploration: results, pit stops and tyre strategy for any Grand Prix
- Strategy analysis: 1-stop vs 2-stop strategies and winners' starting tyres
- Team performance: pit crew speed, podiums, points finishes, DNFs
- Driver insights: finishing positions, including drivers who changed teams
- Decision support: how track temperature and rain relate to pit stops

## Tech stack
Python (requests, Pandas, SQLAlchemy), MySQL, Streamlit, Plotly

## Project structure
```
Pit Wall Analytics
|-- api_client.py          # OpenF1 calls with rate limiting, retries, raw JSON backup
|-- config.py              # settings (API URL, year, database URL from .env)
|-- extract_calendar.py    # Phase 1 download (meetings, sessions)
|-- extract_results.py     # Phase 2 download (drivers, session_result)
|-- extract_pit_stints.py  # Phase 3 download (pit, stints)
|-- extract_weather.py     # Phase 4 download (weather)
|-- clean_calendar.py      # cleaning functions per phase
|-- clean_results.py
|-- clean_pit_stints.py
|-- clean_weather.py
|-- create_tables.py       # creates the database and runs sql/schema.sql
|-- load_calendar.py       # loading functions per phase
|-- load_results.py
|-- load_pit_stints.py
|-- load_weather.py
|-- run_all.py             # runs the whole pipeline with one command
|-- db.py                  # database helper for the app (cached SQL queries)
|-- Home.py                # Streamlit app: Season Dashboard (home page)
|-- pages/
|   |-- 1_Race_Explorer.py
|   |-- 2_Driver_Profile.py
|   |-- 3_Team_Comparison.py
|   |-- 4_Pit_Wall_Leaderboards.py
|-- sql/
|   |-- schema.sql         # all tables, keys and indexes
|   |-- queries_phase1.sql # 7 queries: race calendar
|   |-- queries_phase2.sql # 8 queries: drivers and results
|   |-- queries_phase3.sql # 7 queries: pit stops and tyres
|   |-- queries_phase4.sql # 4 queries: weather
|-- data/raw/              # raw JSON backups (so the API is not called again)
|-- requirements.txt
|-- .env.example
```

## Setup
1. Create and activate a virtual environment:
   `python -m venv venv` then `venv\Scripts\activate` (Windows)
2. Install the packages: `pip install -r requirements.txt`
3. Start MySQL, copy `.env.example` to `.env` and add your MySQL password
4. Run the full pipeline: `python run_all.py`
   (downloads the data, cleans it, creates the tables and loads them;
   files already downloaded are skipped, so a rerun does not call the API again)
5. Start the app: `streamlit run Home.py`

The free OpenF1 tier allows 30 requests per minute, so the scripts wait
2.1 seconds between calls. The first full download takes about 10 minutes.
The Streamlit app never calls the API, it only reads from MySQL.

## Database schema
| Table | Rows | Description |
|---|---|---|
| `meetings` | 24 | One row per Grand Prix (testing excluded) |
| `sessions` | 120 | Practice, qualifying, sprint and race sessions, linked to meetings |
| `teams` | 10 | Team name and colour |
| `drivers` | 21 | Every driver who started at least one race |
| `race_results` | 479 | Result of every driver in every race (team stored per race) |
| `pit_stops` | 821 | Every pit stop |
| `stints` | 1309 | Every tyre stint |
| `race_weather` | 24 | One weather summary row per race |

Relationships: `sessions.meeting_key -> meetings`; `race_results`, `pit_stops`,
`stints` and `race_weather` link to `sessions` (and to `drivers` / `teams`).
Indexes are on `session_key`, `driver_number`, `team_name` and `meeting_key`.
`team_name` is stored in `race_results` (not `drivers`) because some drivers
changed teams during the season.

## Data cleaning
- Removed pre-season testing meetings and their sessions
- Converted date strings to DATETIME (UTC), removed duplicates
- Merged `session_result` with `drivers` on (session_key, driver_number)
  because the results endpoint has no team name
- Missing positions kept as NULL (not classified); gap to leader stored as text
  (for example `+1 LAP`)
- Removed 9 invalid stints (lap_end before lap_start, from 2 races)
- Set unknown tyre compounds to NULL
- Aggregated about 150 weather readings per race into one summary row with Pandas

## Streamlit app
Run with `streamlit run Home.py`. All data is read from MySQL and cached with
`@st.cache_data`.

| Page | What it shows |
|---|---|
| Home (Season Dashboard) | Total races, different winners, total pit stops, fastest stop, table of race winners |
| Race Explorer | Pick a Grand Prix: weather summary, full result, every pit stop and a tyre strategy chart (one bar per driver, split into stints, coloured by compound) |
| Driver Profile | Search a driver: wins, podiums, DNFs, average finish, teams and a race-by-race position chart |
| Team Comparison | Podiums, points finishes, DNFs and average pit stop time per team, in each team's own colour, with a team filter |
| Pit Wall Leaderboards | Fastest pit stops, longest stints and busiest races, with team, race and tyre compound filters |

## Key insights

### Race calendar
- 24 Grand Prix: 16 on permanent circuits, 7 street circuits, 1 temporary road circuit
- 6 Sprint weekends; USA hosted 3 Grand Prix and Italy 2
- Session times from the API are the scheduled window, so all races show
  120 minutes and there is no single "longest race"

### Drivers and teams
- Wins: Verstappen 8, Norris 7, Piastri 7, Russell 2 (4 different winners)
- McLaren led podiums (34) and top-10 finishes (43)
- Best average finishing position (finished races only): Piastri 2.77,
  Verstappen 3.04, Norris 3.61
- Most DNFs: Williams (8), then Aston Martin and Kick Sauber (7 each)
- Lawson and Tsunoda raced for two teams during the season
- 479 race results, one fewer than 24 races x 20 cars (API data gap)

### Pit stops and tyre strategy
- Fastest stop: 1.8 s (Piastri, McLaren, Qatar GP)
- Fastest pit crews on average: Mercedes 2.81 s, Ferrari 2.95 s
- Most stops: Australian and Canadian GP (82 each)
- Longest stint: Tsunoda on HARD tyres, 72 laps at Monaco
- Finishers averaged P9.0 on a 1-stop, P9.8 on a 2-stop and P9.6 on 3+ stops
  (small gap, influenced by race conditions and car pace)
- 17 of 24 winners started on MEDIUM tyres, 3 on INTERMEDIATE, 3 on SOFT, 1 on HARD
- `stop_duration` is missing for 119 of 821 stops (97 of them in the Australian
  and Canadian GP). Stop-time queries filter `stop_duration IS NOT NULL`;
  `pit_duration` is complete.

### Weather
- Hottest races: Mexico City (50.6 C average track temperature), Canadian,
  Austrian and Spanish GP
- Wet races averaged 44.3 pit stops vs 30.8 for dry races, but two races
  (Australian and Canadian GP, 82 stops each) drive that gap; the other four
  wet races average about 25.5 stops
- `had_rain` is true if any reading had rainfall > 0, so a short shower marks a
  whole race as wet (Canadian GP: 49.3 C average track temperature)
- No clear relationship between track temperature band and number of stops

## SQL queries
All queries are in the `sql/` folder (26 queries across 4 phases):
- `queries_phase1.sql`: calendar, circuit types, sprint weekends, LAG window function
- `queries_phase2.sql`: winners, podiums, DNFs, multi-team drivers, average position
- `queries_phase3.sql`: fastest stops, crew ranking, stints, strategy comparison
- `queries_phase4.sql`: hottest races, rain vs pit stops, temperature bands

## Limitations
- Free API tier: 30 requests per minute
- Some pit stops have no `stop_duration` (see insights above)
- Race durations are scheduled windows, not actual race times
- One race has 19 results instead of 20 (API data gap)