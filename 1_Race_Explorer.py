"""Race Explorer: result, pit stops, weather and tyre strategy of one race."""
import plotly.express as px
import streamlit as st

from db import run_query

st.set_page_config(page_title="Race Explorer", page_icon="🏁", layout="wide")
st.title("🏁 Race Explorer")

COMPOUND_COLOURS = {
    "SOFT": "#e10600",
    "MEDIUM": "#f1c40f",
    "HARD": "#d9d9d9",
    "INTERMEDIATE": "#2ecc71",
    "WET": "#3498db",
    "UNKNOWN": "#7f7f7f",
}

# ---- race dropdown ----
races = run_query("""
    SELECT s.session_key, m.meeting_name
    FROM sessions s
    JOIN meetings m ON m.meeting_key = s.meeting_key
    WHERE s.session_name = 'Race'
    ORDER BY m.date_start
""")
race_names = dict(zip(races["session_key"], races["meeting_name"]))
session_key = st.selectbox(
    "Select a Grand Prix", options=list(race_names.keys()),
    format_func=lambda key: race_names[key])
params = {"sk": int(session_key)}

# ---- weather summary ----
weather = run_query("""
    SELECT avg_air_temp, avg_track_temp, max_track_temp, avg_humidity, had_rain
    FROM race_weather WHERE session_key = :sk
""", params)
if weather.empty:
    st.info("No weather data for this race.")
else:
    w = weather.iloc[0]
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Avg air temp (°C)", float(w["avg_air_temp"]))
    c2.metric("Avg track temp (°C)", float(w["avg_track_temp"]))
    c3.metric("Max track temp (°C)", float(w["max_track_temp"]))
    c4.metric("Avg humidity (%)", float(w["avg_humidity"]))
    c5.metric("Rain", "Yes" if w["had_rain"] else "No")

# ---- results ----
results = run_query("""
    SELECT r.position AS Pos, d.name_acronym AS Code, d.full_name AS Driver,
           r.team_name AS Team, r.number_of_laps AS Laps,
           r.gap_to_leader AS Gap, r.dnf AS DNF, r.dns AS DNS, r.dsq AS DSQ
    FROM race_results r
    JOIN drivers d ON d.driver_number = r.driver_number
    WHERE r.session_key = :sk
    ORDER BY r.position IS NULL, r.position
""", params)
results["Pos"] = results["Pos"].astype("Int64")

# ---- pit stops ----
pits = run_query("""
    SELECT d.name_acronym AS Code, d.full_name AS Driver, p.lap_number AS Lap,
           p.pit_duration AS `Pit lane (s)`, p.stop_duration AS `Stationary (s)`
    FROM pit_stops p
    JOIN drivers d ON d.driver_number = p.driver_number
    WHERE p.session_key = :sk
    ORDER BY p.lap_number, d.name_acronym
""", params)

# ---- stints for the strategy chart ----
stints = run_query("""
    SELECT d.name_acronym AS Driver, st.stint_number, st.compound,
           st.lap_start, st.lap_end
    FROM stints st
    JOIN drivers d ON d.driver_number = st.driver_number
    WHERE st.session_key = :sk
      AND st.lap_start IS NOT NULL AND st.lap_end IS NOT NULL
""", params)

tab1, tab2, tab3 = st.tabs(["Result", "Pit stops", "Tyre strategy"])

with tab1:
    st.dataframe(results, width="stretch", hide_index=True)

with tab2:
    st.write(f"{len(pits)} pit stops in this race")
    st.dataframe(pits, width="stretch", hide_index=True)

with tab3:
    if stints.empty:
        st.info("No stint data for this race.")
    else:
        stints["compound"] = stints["compound"].fillna("UNKNOWN")
        stints["laps"] = stints["lap_end"] - stints["lap_start"] + 1
        stints["start"] = stints["lap_start"] - 1

        # finishing order, winner first (this chart draws the first name at the top)
        driver_order = results["Code"].tolist()

        fig = px.bar(
            stints, x="laps", y="Driver", base="start", color="compound",
            orientation="h", color_discrete_map=COMPOUND_COLOURS,
            category_orders={"Driver": driver_order},
            hover_data=["stint_number", "lap_start", "lap_end"],
            labels={"laps": "Lap", "compound": "Tyre"},
        )
        fig.update_traces(marker_line_color="#555555", marker_line_width=1)
        fig.update_layout(height=650, xaxis_title="Lap")
        st.plotly_chart(fig, width="stretch")
        st.caption(f"{len(stints)} stints. One bar per driver "
                   "(finishing order, winner on top), split into tyre stints.")