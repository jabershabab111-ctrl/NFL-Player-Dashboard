import streamlit as st
import nflreadpy as nfl

st.set_page_config(page_title="NFL Player Dashboard", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=Inter:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

h1, h2, h3, .stSubheader {
    font-family: 'Oswald', sans-serif;
    letter-spacing: 0.5px;
}
</style>
""", unsafe_allow_html=True)

st.title("NFL Player Dashboard")
st.write("Live player stats, pulled straight from the field 🏈")

st.subheader("Player Stats")

# Season selector
available_seasons = list(range(2020, 2026))
selected_season = st.selectbox("Season", ["All seasons"] + available_seasons, index=len(available_seasons))

if selected_season == "All seasons":
    df = nfl.load_player_stats(available_seasons)
else:
    df = nfl.load_player_stats([selected_season])

df = df.to_pandas()
# Week selector, based on weeks actually available for that season
available_weeks = sorted(df["week"].dropna().unique())
selected_week = st.selectbox("Week", ["All weeks"] + list(available_weeks))

if selected_week != "All weeks":
    df = df[df["week"] == selected_week]

st.metric("Players in dataset", df['player_display_name'].nunique())

base_cols = ["player_display_name", "position", "team", "week"]

stat_groups = {
    "QB": ["completions", "attempts", "passing_yards", "passing_tds", "passing_interceptions"],
    "RB": ["carries", "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds"],
    "WR": ["receptions", "targets", "receiving_yards", "receiving_tds"],
    "TE": ["receptions", "targets", "receiving_yards", "receiving_tds"],
    "K": ["fg_made", "fg_att", "fg_pct", "fg_long", "pat_made", "pat_att"],
    "P": ["pt_att", "pt_yards", "pt_long", "pt_net_yards"],
    "DEFENSE": ["def_tackles_solo", "def_tackles_for_loss", "def_sacks", "def_qb_hits",
                "def_interceptions", "def_pass_defended", "def_tds", "def_fumbles_forced"],
}

defensive_positions = ["DE", "DT", "LB", "OLB", "MLB", "ILB", "CB", "S", "FS", "SS", "NT", "DB"]

search_name = st.text_input("Search for a player by name")

if search_name:
    matches = df[df["player_display_name"].str.contains(search_name, case=False, na=False)]
    st.write(f"Found {matches['player_display_name'].nunique()} matching player(s)")
    st.dataframe(matches[base_cols + [c for c in df.columns if c not in base_cols]])

else:
    positions = sorted(df["position"].dropna().unique())
    selected_position = st.selectbox("Filter by position", ["All"] + positions)

    row_limit = st.number_input("Rows to show", min_value=5, max_value=max(len(df), 5), value=20, step=5)

    sort_column = None

    if selected_position == "All":
        display_df = df[base_cols].head(row_limit)
    else:
        df = df[df["position"] == selected_position]

        if selected_position in defensive_positions:
            stat_cols = stat_groups["DEFENSE"]
        elif selected_position in stat_groups:
            stat_cols = stat_groups[selected_position]
        else:
            stat_cols = []

        if stat_cols:
            sort_column = st.selectbox("Sort by", stat_cols)
            df = df.sort_values(by=sort_column, ascending=False)

        display_df = df[base_cols + stat_cols].head(row_limit)

    display_df.index = range(1, len(display_df) + 1)
    st.dataframe(display_df)

    if sort_column:
        st.subheader(f"Top {row_limit} by {sort_column}")
        chart_data = display_df.set_index("player_display_name")[sort_column]
        st.bar_chart(chart_data)