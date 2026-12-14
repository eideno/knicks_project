"""
Step 2 -> Transform
Transform the cached HTML files into a clean table. This table will include: every playoff team since 1984,
with their regular season record and playoff record, along with two "jump" metrics.
"""
from io import StringIO

import pandas as pd

from extract import CACHE_DIR, FIRST_SEASON, LAST_SEASON

OUTPUT_PATH = "cache/playoff_jumps.csv"


def load_html(path):
    """Read a cached page from disk"""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def clean_team_name(name):
    """Clean team name by removing any extra whitespace and special characters."""
    return name.split("(")[0].replace("*", "").strip()


def regular_season_table(season):
    """One row per team. Include regular season wins, losses, and win percentage."""
    html = load_html(f"{CACHE_DIR}/{season}_regular_season.html")
    tables = pd.read_html(StringIO(html), match="W/L%")    # only tables that have a "W/L%" column

    frames = []
    for t in tables:
        t = t.rename(columns={t.columns[0]: "Team"})   # first column is "Western Conference", "Eastern Conference", etc.
        frames.append(t[["Team", "W", "L"]])
    df = pd.concat(frames)

# division tables have a "Team" column that is just the division name, so we drop those rows
    df["W"] = pd.to_numeric(df["W"], errors="coerce")
    df["L"] = pd.to_numeric(df["L"], errors="coerce")
    df = df.dropna()

    df["Team"] = df["Team"].apply(clean_team_name)
    df = df.drop_duplicates(subset="Team")  # some teams appear in multiple tables, so we drop duplicates

    df["season"] = season
    df["reg_win_pct"] = df["W"]/(df["W"] + df["L"])
    return df.rename(columns={"W": "reg_wins", "L": "reg_losses"})


def playoff_table(season):
    """One row per team. Include playoff wins, losses, and win percentage."""
    html = load_html(f"{CACHE_DIR}/{season}_playoffs.html")
    html = html.replace("<!--", "").replace("-->", "")  # removes hidden comments, which can break the table parser

    df = pd.read_html(StringIO(html)) [0]
    df.columns = [col[1] for col in df.columns]  # flatten multi-index columns
    df = df[["Rk", "Team", "Overall"]]
    df = df.rename(columns={"Rk": "playoff_rank"}) # Basketball Reference ranks teams by playoff finish (example: 1 = champion, 2 = runner-up, 3 = conference finalist, etc.)

    df["Team"] = df["Team"].apply(clean_team_name)
    df[["playoff_wins", "playoff_losses"]] = df["Overall"].str.split("-", expand=True).astype(int) # recorsd is in the format "wins-losses" (example: 14-9 -> 14, 9)

    df["season"] = season
    df["playoff_win_pct"] = df["playoff_wins"]/(df["playoff_wins"] + df["playoff_losses"])
    return df.drop(columns=["Overall"])

def build_dataset():
    """Build a dataset of all playoff teams since 1984, with their regular season and playoff records, along with both "jump" metrics."""
    seasons = range(FIRST_SEASON, LAST_SEASON + 1)
    regular = pd.concat([regular_season_table(s) for s in seasons])
    playoffs = pd.concat([playoff_table(s) for s in seasons])

    df = pd.merge(playoffs, regular, on=["season", "Team"], how="left")  # only keep teams that made the playoffs

    unmatched = df[df["reg_win_pct"].isna()]
    if len(unmatched) > 0:
        print("Warning: no regular season matches found for:")
        print(unmatched[["season", "Team"]])

    # metric 1 -> win percentage difference from regular season to playoffs
    df["jump_win_pct"] = df["playoff_win_pct"] - df["reg_win_pct"]

    # metric 2 -> rank jump from regular season to playoffs (rank the playoff teams by their regular season record within each season)
    df["reg_rank"] = df.groupby("season")["reg_win_pct"].rank(ascending=False, method="min")
    df["rank_jump"] = df["reg_rank"] - df["playoff_rank"]
    return df.sort_values("rank_jump", ascending=False)


def save_output(df, path=OUTPUT_PATH):
    """Step 3 -> Load: save clean table for dashboard"""
    df.to_csv(path, index=False)
    print(f"saved {len(df)} rows to {path}")

if __name__ == "__main__":
    df = build_dataset()
    print(df.head(10))
    print(df[(df["Team"] == "New York Knicks") & (df["season"] == 2026)])
    # confirm that playoff rank is the correct playoff finish (2025: OKC, Indiana, Knicks, Minnesota)
    print(df[(df["season"] == 2025)].sort_values("playoff_rank")[["Team", "playoff_rank", "reg_rank", "rank_jump"]].head(4))
    save_output(df)


