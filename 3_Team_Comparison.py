"""Team Comparison: podiums, points finishes, DNFs and pit crew speed."""
import plotly.express as px
import streamlit as st

from db import run_query

st.set_page_config(page_title="Team Comparison", page_icon="🏆", layout="wide")
st.title("🏆 Team Comparison")

# ---- one row per team with every metric ----
teams = run_query("""
    SELECT t.team_name,
           t.team_colour,
           COALESCE(res.races, 0)    AS driver_races,
           COALESCE(res.podiums, 0)  AS podiums,
           COALESCE(res.points, 0)   AS points_finishes,
           COALESCE(res.dnfs, 0)     AS dnfs,
           pit.avg_stop_seconds,
           pit.stops_measured
    FROM teams t
    LEFT JOIN (
        SELECT team_name,
               COUNT(*)                         AS races,
               SUM(position BETWEEN 1 AND 3)    AS podiums,
               SUM(position BETWEEN 1 AND 10)   AS points,
               SUM(dnf)                         AS dnfs
        FROM race_results
        GROUP BY team_name
    ) res ON res.team_name = t.team_name
    LEFT JOIN (
        SELECT rr.team_name,
               ROUND(AVG(p.stop_duration), 2) AS avg_stop_seconds,
               COUNT(p.stop_duration)         AS stops_measured
        FROM pit_stops p
        JOIN race_results rr ON rr.session_key = p.session_key
                            AND rr.driver_number = p.driver_number
        WHERE p.stop_duration IS NOT NULL
        GROUP BY rr.team_name
    ) pit ON pit.team_name = t.team_name
""")

# each team uses its own colour from the Teams table
colour_map = {row.team_name: f"#{row.team_colour}"
              for row in teams.itertuples() if row.team_colour}

# ---- team filter ----
all_teams = sorted(teams["team_name"].tolist())
selected = st.multiselect("Teams to compare", all_teams, default=all_teams)
if not selected:
    st.warning("Select at least one team.")
    st.stop()
view = teams[teams["team_name"].isin(selected)].copy()


def bar_chart(data, column, title, ascending=False):
    """Horizontal bar chart, one bar per team, in the team's own colour."""
    data = data.dropna(subset=[column]).sort_values(column, ascending=ascending)
    fig = px.bar(data, x=column, y="team_name", orientation="h",
                 color="team_name", color_discrete_map=colour_map,
                 text=column, title=title,
                 labels={column: title, "team_name": ""})
    fig.update_yaxes(categoryorder="array",
                     categoryarray=data["team_name"].tolist()[::-1])
    fig.update_layout(showlegend=False, height=380)
    return fig


col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(bar_chart(view, "podiums", "Podium finishes"),
                    width="stretch")
with col2:
    st.plotly_chart(bar_chart(view, "points_finishes",
                              "Points finishes (top 10)"), width="stretch")

col3, col4 = st.columns(2)
with col3:
    st.plotly_chart(bar_chart(view, "dnfs", "DNFs (most unreliable first)"),
                    width="stretch")
with col4:
    st.plotly_chart(bar_chart(view, "avg_stop_seconds",
                              "Average pit stop time (s), fastest first",
                              ascending=True), width="stretch")
    st.caption("Only stops with a measured stationary time are included.")

st.subheader("Comparison table")
table = view.drop(columns=["team_colour"]).rename(columns={
    "team_name": "Team", "driver_races": "Driver races",
    "podiums": "Podiums", "points_finishes": "Points finishes",
    "dnfs": "DNFs", "avg_stop_seconds": "Avg stop (s)",
    "stops_measured": "Stops measured"})
st.dataframe(table.sort_values("Podiums", ascending=False),
             width="stretch", hide_index=True)