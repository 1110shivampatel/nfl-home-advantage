# NFL Home Advantage

One metric, one chart: how often does the home team win?

## The metric

Home-team win percentage by season: the share of regular-season games won by the home team. Computed from nflverse game data, 1999-2025, 6,967 games.

## What the data says

- Overall, home teams won 56.0% of games (3,905 of 6,967).
- 1999-2003: 57.9%. 2021-2025: 53.9%. Home advantage is shrinking.
- Peak: 2003, 61.3%.
- Low: 2020, 49.6%. The only season below 50%. The stadiums were empty.
- Takeaway: home advantage was never about the building. It was about the people in it.

## Dashboard

`dashboard/index.html` is a standalone page with the headline numbers, an interactive chart, an era comparison, and the full season-by-season table. Open it in any browser, no server needed. It is generated from the data, so anyone can recreate it:

```bash
python src/build_dashboard.py   # reads data/home_win_pct_by_season.csv, writes dashboard/index.html
```

## Reproduce it

```bash
pip install pandas matplotlib
python src/compute_home_win_pct.py   # downloads games.csv from nflverse, writes data/home_win_pct_by_season.csv
python src/plot_home_win_pct.py      # renders images/home-win-pct-1999-2025.png
python src/build_dashboard.py        # builds dashboard/index.html from the data
```

## Data

- Source: nflverse, `games.csv` (https://github.com/nflverse/nfldata)
- Regular season only. Ties count as not won. The 2026 season is in progress and excluded.

## Files

- `data/home_win_pct_by_season.csv` — home win % by season, 1999-2025, with games, home wins, and ties
- `src/compute_home_win_pct.py` — downloads the raw data and computes the metric
- `src/plot_home_win_pct.py` — renders the chart
- `src/build_dashboard.py` — builds the dashboard page from the data
- `dashboard/index.html` — the dashboard (open in a browser, no server needed)
- `images/home-win-pct-1999-2025.png` — the chart
- `images/dashboard-preview.png` — screenshot of the full dashboard
