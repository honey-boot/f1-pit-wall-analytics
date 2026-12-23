"""Driver Profile: season summary and race-by-race results of one driver."""
import pandas as pd
import plotly.express as px
import streamlit as st

from db import run_query

st.set_page_config(page_title="Driver Profile", page_icon="👤", layout="wide")
st.title("👤 Driver Profile")

# ---- driver search (type in the box to filter) ----
drivers = run_query("SELECT driver_number, full_name FROM drivers ORDER BY full_name")
names = dict(zip(drivers["driver_number"], drivers["full_name"]))
driver_number = st.selectbox(
    "Search a driver (type a name)", options=list(names.keys()),
    format_func=lambda number: f"{names[number]} (#{number})")
params = {"dn": int(driver_number)}

# ---- season summary ----
stats = run_query("""
    SELECT COUNT(*)                                   AS races,
           COALESCE(SUM(position = 1), 0)             AS wins,
           COALESCE(SUM(position BETWEEN 1 AND 3), 0) AS podiums,
           COALESCE(SUM(dnf), 0)                      AS dnfs,
           ROUND(AVG(position), 2)                    AS avg_position
    FROM race_results
    WHERE driver_number = :dn
""", params).iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Races entered", int(stats["races"]))
c2.metric("Wins", int(stats["wins"]))
c3.metric("Podiums", int(stats["podiums"]))
c4.metric("DNFs", int(stats["dnfs"]))
c5.metric("Avg finish (classified)",
          "-" if pd.isna(stats["avg_position"]) else float(stats["avg_position"]))

# ---- race by race ----
results = run_query("""
    SELECT m.meeting_name AS Race, r.team_name AS Team, r.position AS Pos,
           r.number_of_laps AS Laps, r.gap_to_leader AS Gap,
           r.dnf, r.dns, r.dsq
    FROM race_results r
    JOIN sessions s ON s.session_key = r.session_key
    JOIN meetings m ON m.meeting_key = s.meeting_key
    WHERE r.driver_number = :dn
    ORDER BY m.date_start
""", params)


def race_status(row):
    """One readable status per race."""
    if row["dns"]:
        return "DNS"
    if row["dsq"]:
        return "DSQ"
    if row["dnf"]:
        return "DNF"
    return "Not classified" if pd.isna(row["Pos"]) else "Finished"


results["Status"] = results.apply(race_status, axis=1)
results["Race"] = results["Race"].str.replace(" Grand Prix", "", regex=False)
results["Pos"] = pd.to_numeric(results["Pos"], errors="coerce")

teams = results["Team"].unique().tolist()
st.write("**Teams in 2025:** " + ", ".join(teams))

st.subheader("Finishing position race by race")
fig = px.line(results, x="Race", y="Pos", markers=True,
              hover_data=["Team", "Status"])
fig.update_yaxes(autorange="reversed", title="Finishing position", dtick=2)
fig.update_xaxes(tickangle=-45, title=None)
fig.update_layout(height=450)
st.plotly_chart(fig, width="stretch")
st.caption("P1 is at the top. Gaps in the line are races where the driver "
           "was not classified (DNF, DNS or DSQ).")

st.subheader("All results")
table = results[["Race", "Team", "Pos", "Status", "Laps", "Gap"]].copy()
table["Pos"] = table["Pos"].astype("Int64")
st.dataframe(table, width="stretch", hide_index=True)