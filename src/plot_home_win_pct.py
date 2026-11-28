"""Render the NFL home win % chart (1999-2025).

Reads data/home_win_pct_by_season.csv and writes
images/home-win-pct-1999-2025.png.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA_PATH = "data/home_win_pct_by_season.csv"
OUT_PATH = "images/home-win-pct-1999-2025.png"


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    full = df[df["season"] <= 2025].copy()

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    fig.patch.set_facecolor("#F7F1E3")
    ax.set_facecolor("#F7F1E3")

    ax.plot(
        full["season"],
        full["home_win_pct"],
        color="#1B6B4A",
        lw=3,
        marker="o",
        markersize=5,
        markerfacecolor="#F7F1E3",
        markeredgewidth=2,
        zorder=3,
    )
    ax.axhline(50, color="#8A8578", lw=1.5, ls="--", zorder=1)
    ax.text(1999.2, 50.7, "50% — break even", fontsize=11, color="#8A8578")

    ax.scatter([2003], [61.3], s=110, color="#D97706", zorder=4)
    ax.annotate(
        "2003: 61.3% — the peak",
        xy=(2003, 61.3),
        xytext=(2005.5, 62.8),
        fontsize=12,
        color="#8C4A00",
        weight="bold",
        arrowprops=dict(arrowstyle="->", color="#D97706", lw=1.5),
    )
    ax.scatter([2020], [49.6], s=110, color="#B3402A", zorder=4)
    ax.annotate(
        "2020: 49.6% — empty stadiums,\nthe only season below 50%",
        xy=(2020, 49.6),
        xytext=(2013.2, 46.2),
        fontsize=12,
        color="#8C2B1A",
        weight="bold",
        arrowprops=dict(arrowstyle="->", color="#B3402A", lw=1.5),
    )

    ax.set_ylim(45, 65)
    ax.set_xlim(1998.5, 2025.5)
    ax.set_xticks(range(1999, 2026, 2))
    ax.set_ylabel("Home team win %", fontsize=12, color="#3A382F")
    ax.tick_params(colors="#3A382F", labelsize=11)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="y", color="#DDD5C0", lw=0.8)
    ax.set_axisbelow(True)

    ax.set_title(
        "NFL home teams win less than they used to",
        fontsize=20,
        weight="bold",
        color="#1F1D17",
        loc="left",
        pad=14,
    )
    fig.text(
        0.065,
        0.92,
        "Share of regular-season games won by the home team, 1999–2025",
        fontsize=13,
        color="#5A564A",
    )
    fig.text(
        0.065,
        0.02,
        "Source: nflverse games.csv (nflverse/nfldata) · 6,967 games · Ties count as not won · 2026 season in progress, excluded",
        fontsize=10,
        color="#8A8578",
    )

    plt.tight_layout(rect=[0, 0.04, 1, 0.90])
    plt.savefig(OUT_PATH, facecolor="#F7F1E3", bbox_inches="tight")
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()
