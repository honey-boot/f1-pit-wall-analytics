"""Pit Wall Leaderboards: fastest stops, longest stints, busiest races."""
import plotly.express as px
import streamlit as st

from db import run_query

st.set_page_config(page_title="Pit Wall Leaderboards", page_icon="⏱️",
                   layout="wide")
st.title("⏱️ Pit Wall Leaderboards")

# ---- filter options ----
team_options = run_query("SELECT team_name FROM teams ORDER BY team_name")["team_name"].tolist()
race_options = run_query("""
    SELECT m.meeting_name
    FROM sessions s JOIN meetings m ON m.meeting_key = s.meeting_key
    WHERE s.session_name = 'Race' ORDER BY m.date_start
""")["meeting_name"].tolist()
compound_options = run_query("""
    SELECT DISTINCT compound FROM stints WHERE compound IS NOT NULL ORDER BY compound
""")["compound"].tolist()

# ---- sidebar filters ----
st.sidebar.header("Filters")
teams_sel = st.sidebar.multiselect("Team", team_options, default=team_options)
races_sel = st.sidebar.multiselect("Race", race_options, default=race_options)
compounds_sel = st.sidebar.multiselect("Tyre compound (stints tab)",
                                       compound_options, default=compound_options)
top_n = st.sidebar.slider("Rows to show", min_value=5, max_value=50, value=10, step=5)

if not teams_sel or not races_sel:
    st.warning("Select at least one team and one race in the sidebar.")
    st.stop()

# ---- one row per stop / stint, with team, race and driver ----
pits = run_query("""
    SELECT m.meeting_name AS Race, d.full_name AS Driver, rr.team_name AS Team,
           p.lap_number AS Lap, p.pit_duration, p.stop_duration
    FROM pit_stops p
    JOIN race_results rr ON rr.session_key = p.session_key
                        AND rr.driver_number = p.driver_number
    JOIN drivers d  ON d.driver_number = p.driver_number
    JOIN sessions s ON s.session_key = p.session_key
    JOIN meetings m ON m.meeting_key = s.meeting_key
""")
stints = run_query("""
    SELECT m.meeting_name AS Race, d.full_name AS Driver, rr.team_name AS Team,
           st.stint_number, st.compound AS Compound, st.lap_start, st.lap_end,
           (st.lap_end - st.lap_start + 1) AS stint_laps
    FROM stints st
    JOIN race_results rr ON rr.session_key = st.session_key
                        AND rr.driver_number = st.driver_number
    JOIN drivers d  ON d.driver_number = st.driver_number
    JOIN sessions s ON s.session_key = st.session_key
    JOIN meetings m ON m.meeting_key = s.meeting_key
    WHERE st.lap_start IS NOT NULL AND st.lap_end IS NOT NULL
""")

# ---- apply the filters ----
pits = pits[pits["Team"].isin(teams_sel) & pits["Race"].isin(races_sel)]
stints = stints[stints["Team"].isin(teams_sel) & stints["Race"].isin(races_sel)
                & stints["Compound"].isin(compounds_sel)]

tab1, tab2, tab3 = st.tabs(["Fastest pit stops", "Longest stints",
                            "Most pit stops in a race"])

with tab1:
    fastest = (pits.dropna(subset=["stop_duration"])
               .sort_values("stop_duration").head(top_n)
               .rename(columns={"stop_duration": "Stationary (s)",
                                "pit_duration": "Pit lane (s)"}))
    st.caption("Ranked by stationary time (stop_duration). Stops without a "
               "measured stationary time are excluded.")
    st.dataframe(fastest[["Driver", "Team", "Race", "Lap",
                          "Stationary (s)", "Pit lane (s)"]],
                 width="stretch", hide_index=True)

with tab2:
    longest = stints.sort_values("stint_laps", ascending=False).head(top_n)
    longest = longest.rename(columns={"stint_laps": "Laps",
                                      "stint_number": "Stint"})
    st.dataframe(longest[["Driver", "Team", "Race", "Compound", "Stint",
                          "Laps"]], width="stretch", hide_index=True)

with tab3:
    per_race = (pits.groupby("Race").size().reset_index(name="Pit stops")
                .sort_values("Pit stops", ascending=False).head(top_n))
    if per_race.empty:
        st.info("No pit stops for the selected filters.")
    else:
        fig = px.bar(per_race, x="Pit stops", y="Race", orientation="h",
                     text="Pit stops")
        fig.update_yaxes(categoryorder="array",
                         categoryarray=per_race["Race"].tolist()[::-1])
        fig.update_layout(height=max(300, 40 * len(per_race)))
        st.plotly_chart(fig, width="stretch")
        st.dataframe(per_race, width="stretch", hide_index=True)