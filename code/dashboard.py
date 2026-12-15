"""
Step 4 -> Dashboard
Streamlit app built from pipeline output (cache/playoff_jumps.csv).
Run from repo root:  streamlit run code/dashboard.py
"""
import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = "cache/playoff_jumps.csv"
TARGET = "2026 New York Knicks"

METRICS = {
    "Rank jump (regular-season rank minus playoff finish)": "rank_jump",
    "Win % jump (playoff win % minus regular-season win %)": "jump_win_pct",
}

# colors and font for every chart
CARD = "#FFFFFF"
INK = "#2B2B2B"       
GRID = "#E5E7EB"      
MUTED = "#1D4E89"     # muted brown for other teams
KNICKS = "#F58426"    # Knicks orange for the highlight
FONT = "Arial, sans-serif"
COLORS = {"2026 Knicks": KNICKS, "Other teams": MUTED}


def style_chart(fig):
    """Apply the same fonts, colors, and background to any Plotly chart."""
    fig.update_layout(
        font={"family": FONT, "color": INK, "size": 16},
        title_font={"size": 20},
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True)
    return fig


@st.cache_data   # read CSV once, not on every click
def load_data(path):
    df = pd.read_csv(path)
    df["label"] = df["season"].astype(str) + " " + df["Team"]
    df["highlight"] = df["label"].apply(lambda x: "2026 Knicks" if x == TARGET else "Other teams")
    return df


st.title("Did the 2026 Knicks make the biggest playoff jump in NBA history?")
st.caption("Every NBA playoff team since 1984 (16 team format). Data: Basketball Reference.")

try:
    df = load_data(DATA_PATH)
except FileNotFoundError:
    st.error("No data found. Run `python code/pipeline.py` first.")
    st.stop()

# user controls
metric_name = st.selectbox("Jump metric", list(METRICS.keys()))
metric = METRICS[metric_name]
top_n = st.slider("Number of teams in the chart", 5, 25, 15)

# headline numbers for the 2026 Knicks
knicks = df[df["label"] == TARGET].iloc[0]
all_time_rank = (df[metric] > knicks[metric]).sum() + 1   # teams tied share a rank

col1, col2, col3 = st.columns(3)
col1.metric("2026 Knicks jump", round(knicks[metric], 3))
col2.metric("All-time rank", f"{all_time_rank} of {len(df)}")
col3.metric("Playoff record", f"{knicks['playoff_wins']}-{knicks['playoff_losses']}")

# chart 1 -> biggest jumps
top = df.sort_values(metric, ascending=False).head(top_n).copy()
fig_bar = px.bar(
    top, x=metric, y="label", orientation="h", color="highlight",
    color_discrete_map=COLORS,
    hover_data=["reg_wins", "reg_losses", "playoff_wins", "playoff_losses"],
    labels={"rank_jump": "Rank jump", "jump_win_pct": "Win % jump"},
    title=f"Top {top_n} jumps: {metric_name}",
)
fig_bar.update_layout(height=150 + 28 * top_n, yaxis={"categoryorder": "total ascending"}, yaxis_title="", showlegend=False)
st.plotly_chart(style_chart(fig_bar), theme=None)   # theme=None -> keeps Streamlit from overriding our colors

# chart 2 -> every playoff team, regular season vs playoffs
fig_scatter = px.scatter(
    df, x="reg_win_pct", y="playoff_win_pct", color="highlight",
    color_discrete_map=COLORS,
    hover_name="label",
    title="Every playoff team since 1984: regular season vs playoffs",
    labels={"reg_win_pct": "Regular-season win %", "playoff_win_pct": "Playoff win %", "highlight": ""},
)
fig_scatter.add_shape(type="line", x0=0, y0=0, x1=1, y1=1, line={"dash": "dash", "color": "gray"})   # diagonal -> name win % both times
fig_scatter.update_traces(marker={"size": 7, "opacity": 0.4})   # smaller, transparent dots so overlaps are visible
fig_scatter.update_traces(marker={"size": 14, "opacity": 1}, selector={"name": "2026 Knicks"})   # make Knicks dot stand outpl
fig_scatter.update_xaxes(range=[0.3, 0.95])   # zooms in to where teams actually are
st.plotly_chart(style_chart(fig_scatter), theme=None)
st.caption("Teams above the dashed line won a higher share of games in the playoffs than in the regular season.")