"""Season Dashboard (home page)."""
import streamlit as st

from db import run_query

st.set_page_config(page_title="Pit Wall Analytics", page_icon="🏎️", layout="wide")
st.title("🏎️ Pit Wall Analytics: F1 2025")
st.caption("Race results, pit stops, tyre strategy and weather "
           "from the OpenF1 API (data is read from MySQL)")

kpis = run_query("""
    SELECT
      (SELECT COUNT(*) FROM sessions WHERE session_name = 'Race')                 AS total_races,
      (SELECT COUNT(DISTINCT driver_number) FROM race_results WHERE position = 1) AS different_winners,
      (SELECT COUNT(*) FROM pit_stops)                                            AS total_pit_stops,
      (SELECT MIN(stop_duration) FROM pit_stops)                                  AS fastest_stop
""").iloc[0]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Races", int(kpis["total_races"]))
col2.metric("Different winners", int(kpis["different_winners"]))
col3.metric("Total pit stops", int(kpis["total_pit_stops"]))
col4.metric("Fastest stop (s)", f"{float(kpis['fastest_stop']):.1f}")

st.subheader("Race winners")
winners = run_query("""
    SELECT m.meeting_name AS `Grand Prix`, d.full_name AS Winner, r.team_name AS Team
    FROM race_results r
    JOIN sessions s ON s.session_key = r.session_key
    JOIN meetings m ON m.meeting_key = s.meeting_key
    JOIN drivers d  ON d.driver_number = r.driver_number
    WHERE r.position = 1
    ORDER BY m.date_start
""")
st.dataframe(winners, width="stretch", hide_index=True)