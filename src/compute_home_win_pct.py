"""Compute NFL home-team win percentage by season.

Downloads the raw game log from nflverse, keeps regular-season games,
and writes one row per season: games played, home wins, ties, and the
home win share. Ties count as not won.

Source: https://github.com/nflverse/nfldata (games.csv)
"""

import pandas as pd

GAMES_URL = "https://github.com/nflverse/nfldata/raw/master/data/games.csv"
OUT_PATH = "data/home_win_pct_by_season.csv"


def main() -> None:
    df = pd.read_csv(GAMES_URL)
    reg = df[(df["game_type"] == "REG") & df["home_score"].notna() & df["away_score"].notna()].copy()
    reg["home_win"] = (reg["home_score"] > reg["away_score"]).astype(int)
    reg["tie"] = (reg["home_score"] == reg["away_score"]).astype(int)

    by_season = reg.groupby("season").agg(
        games=("home_win", "size"),
        home_wins=("home_win", "sum"),
        ties=("tie", "sum"),
    ).reset_index()
    by_season["home_win_pct"] = (by_season["home_wins"] / by_season["games"] * 100).round(1)

    # The 2026 season is in progress; keep only complete seasons.
    complete = by_season[by_season["season"] <= 2025]
    complete.to_csv(OUT_PATH, index=False)

    print(complete.to_string(index=False))
    print()
    print(f"Complete seasons: {int(complete['season'].min())}-{int(complete['season'].max())}")
    print(f"Games: {int(complete['games'].sum())}, home wins: {int(complete['home_wins'].sum())}")
    print(f"Overall home win %: {round(complete['home_wins'].sum() / complete['games'].sum() * 100, 1)}")


if __name__ == "__main__":
    main()
