"""Build the repo dashboard: a self-contained HTML page from the CSV.

Reads data/home_win_pct_by_season.csv and writes dashboard/index.html,
with the season data embedded and the chart drawn as inline SVG
(no CDN, no JavaScript dependency, so the page works offline and
anyone can recreate it exactly).

    python src/build_dashboard.py

Then open dashboard/index.html in a browser (or serve it with GitHub Pages).
"""

import json
import os

import pandas as pd

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(REPO_DIR, "data", "home_win_pct_by_season.csv")
OUT_PATH = os.path.join(REPO_DIR, "dashboard", "index.html")

# SVG chart geometry
W, H = 900, 340
X0, X1 = 50, 880
Y0, Y1 = 20, 300  # top, bottom
PCT_MIN, PCT_MAX = 45, 65


def sx(season):
    return X0 + (season - 1999) / 26 * (X1 - X0)


def sy(pct):
    return Y1 - (pct - PCT_MIN) / (PCT_MAX - PCT_MIN) * (Y1 - Y0)


def build_chart(seasons, pcts, peak_season, peak_pct, low_season, low_pct):
    parts = []
    # horizontal gridlines + labels
    for v in (45, 50, 55, 60, 65):
        y = sy(v)
        dash = ' stroke-dasharray="6,6"' if v == 50 else ""
        color = "#8a8578" if v == 50 else "#e3dcc8"
        parts.append(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}" stroke="{color}" stroke-width="1.5"{dash}/>')
        parts.append(f'<text x="{X0 - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="12" fill="#5a564a">{v}%</text>')
    # line
    pts = " ".join(f"{sx(s):.1f},{sy(p):.1f}" for s, p in zip(seasons, pcts))
    parts.append(f'<polyline points="{pts}" fill="none" stroke="#1b6b4a" stroke-width="3" stroke-linejoin="round"/>')
    # x labels every 2 years
    for s in range(1999, 2026, 2):
        parts.append(f'<text x="{sx(s):.1f}" y="{H - 4}" text-anchor="middle" font-size="12" fill="#5a564a">{s}</text>')
    # points
    for s, p in zip(seasons, pcts):
        if s == peak_season:
            parts.append(f'<circle cx="{sx(s):.1f}" cy="{sy(p):.1f}" r="7" fill="#d97706" stroke="#fff" stroke-width="2"><title>{s}: {p:.1f}% — the peak</title></circle>')
            parts.append(f'<text x="{sx(s) + 12:.1f}" y="{sy(p) - 10:.1f}" font-size="13" font-weight="700" fill="#8c4a00">{s}: {p:.1f}% — the peak</text>')
        elif s == low_season:
            parts.append(f'<circle cx="{sx(s):.1f}" cy="{sy(p):.1f}" r="7" fill="#b3402a" stroke="#fff" stroke-width="2"><title>{s}: {p:.1f}% — the low</title></circle>')
            parts.append(f'<text x="{sx(s) - 130:.1f}" y="{sy(p) + 26:.1f}" font-size="13" font-weight="700" fill="#8c2b1a">{s}: {p:.1f}% — empty stadiums</text>')
        else:
            parts.append(f'<circle cx="{sx(s):.1f}" cy="{sy(p):.1f}" r="4" fill="#f7f1e3" stroke="#1b6b4a" stroke-width="2"><title>{s}: {p:.1f}%</title></circle>')
    parts.append(f'<text x="{X0}" y="{sy(50) - 8:.1f}" font-size="12" fill="#8a8578">50% — break even</text>')
    inner = "\n      ".join(parts)
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Line chart of NFL home win percentage by season, 1999 to 2025">
      {inner}
    </svg>"""


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    full = df[df["season"] <= 2025].copy()

    seasons = [int(s) for s in full["season"]]
    pcts = [float(p) for p in full["home_win_pct"]]
    games = [int(g) for g in full["games"]]
    home_wins = [int(w) for w in full["home_wins"]]
    ties = [int(t) for t in full["ties"]]

    total_games = int(full["games"].sum())
    total_wins = int(full["home_wins"].sum())
    overall = round(total_wins / total_games * 100, 1)

    early = full[full["season"] <= 2003]
    late = full[full["season"] >= 2021]
    early_avg = round(early["home_wins"].sum() / early["games"].sum() * 100, 1)
    late_avg = round(late["home_wins"].sum() / late["games"].sum() * 100, 1)
    era_change = round(late_avg - early_avg, 1)

    peak = full.loc[full["home_win_pct"].idxmax()]
    low = full.loc[full["home_win_pct"].idxmin()]
    peak_season, peak_pct = int(peak["season"]), float(peak["home_win_pct"])
    low_season, low_pct = int(low["season"]), float(low["home_win_pct"])

    chart_svg = build_chart(seasons, pcts, peak_season, peak_pct, low_season, low_pct)

    rows = "\n".join(
        f"""<tr class="{'peak' if s == peak_season else 'low' if s == low_season else ''}">
          <td>{s}</td><td>{g}</td><td>{w}</td><td>{t}</td><td>{p:.1f}%</td>
        </tr>"""
        for s, g, w, t, p in zip(seasons, games, home_wins, ties, pcts)
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NFL Home Advantage, 1999-2025</title>
<style>
  :root {{ --cream: #f7f1e3; --ink: #1f1d17; --muted: #5a564a; --green: #1b6b4a;
          --amber: #d97706; --red: #b3402a; --card: #fffdf7; --line: #e3dcc8; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--cream); color: var(--ink);
         font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  .wrap {{ max-width: 960px; margin: 0 auto; padding: 40px 20px 64px; }}
  header h1 {{ font-size: 34px; margin: 0 0 8px; letter-spacing: -0.5px; }}
  header p {{ margin: 0; color: var(--muted); font-size: 17px; line-height: 1.5; }}
  .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 28px 0; }}
  .kpi {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px;
         padding: 18px; }}
  .kpi .num {{ font-size: 32px; font-weight: 800; }}
  .kpi .lbl {{ color: var(--muted); font-size: 13px; margin-top: 4px; line-height: 1.4; }}
  .kpi.green .num {{ color: var(--green); }}
  .kpi.amber .num {{ color: var(--amber); }}
  .kpi.red .num {{ color: var(--red); }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px;
          padding: 22px; margin-bottom: 18px; }}
  .card h2 {{ font-size: 19px; margin: 0 0 6px; }}
  .card .sub {{ color: var(--muted); font-size: 14px; margin: 0 0 16px; line-height: 1.5; }}
  .note {{ font-size: 14px; line-height: 1.6; color: var(--muted); }}
  .note b {{ color: var(--ink); }}
  .eras {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .era {{ border-radius: 12px; padding: 16px 18px; }}
  .era .pct {{ font-size: 30px; font-weight: 800; }}
  .era .lbl {{ font-size: 13px; color: var(--muted); margin-top: 2px; }}
  .era.old {{ background: #eef4ee; }} .era.old .pct {{ color: var(--green); }}
  .era.new {{ background: #fdf1e7; }} .era.new .pct {{ color: var(--amber); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: right; padding: 8px 10px; border-bottom: 1px solid var(--line); }}
  th:first-child, td:first-child {{ text-align: left; }}
  th {{ color: var(--muted); font-weight: 600; }}
  tr.peak td {{ background: #fdf1e7; font-weight: 600; }}
  tr.low td {{ background: #fbe9e5; font-weight: 600; }}
  tfoot td {{ font-weight: 800; border-bottom: none; }}
  footer {{ color: var(--muted); font-size: 13px; line-height: 1.6; margin-top: 8px; }}
  footer a {{ color: var(--green); }}
  @media (max-width: 640px) {{
    .kpis {{ grid-template-columns: repeat(2, 1fr); }}
    .eras {{ grid-template-columns: 1fr; }}
    header h1 {{ font-size: 26px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>NFL home teams win less than they used to</h1>
    <p>Share of regular-season games won by the home team, 1999&ndash;2025.
       One metric, 27 seasons, {total_games:,} games.</p>
  </header>

  <div class="kpis">
    <div class="kpi green"><div class="num">{overall}%</div><div class="lbl">Home win %, 1999&ndash;2025 ({total_wins:,} of {total_games:,} games)</div></div>
    <div class="kpi amber"><div class="num">{peak_pct:.1f}%</div><div class="lbl">Peak, {peak_season} — the best home season</div></div>
    <div class="kpi red"><div class="num">{low_pct:.1f}%</div><div class="lbl">Low, {low_season} — empty stadiums, the only season below 50%</div></div>
    <div class="kpi"><div class="num">{era_change:+.1f} pts</div><div class="lbl">Home win %, 1999&ndash;2003 ({early_avg}%) vs 2021&ndash;2025 ({late_avg}%)</div></div>
  </div>

  <div class="card">
    <h2>Home win % by season</h2>
    <p class="sub">Hover any point for the exact number. The dashed line is 50%, break even.</p>
    {chart_svg}
    <p class="note"><b>2003: {peak_pct:.1f}%</b> — the peak. <b>2020: {low_pct:.1f}%</b> — the stadiums were empty, and home-field advantage disappeared. Take the crowd out and the edge goes with it.</p>
  </div>

  <div class="card">
    <h2>Home advantage is shrinking</h2>
    <p class="sub">Five-season averages at the start and the end of the sample.</p>
    <div class="eras">
      <div class="era old"><div class="pct">{early_avg}%</div><div class="lbl">1999&ndash;2003 average</div></div>
      <div class="era new"><div class="pct">{late_avg}%</div><div class="lbl">2021&ndash;2025 average</div></div>
    </div>
  </div>

  <div class="card">
    <h2>Every season</h2>
    <p class="sub">Regular season only. Ties count as not won.</p>
    <table>
      <thead><tr><th>Season</th><th>Games</th><th>Home wins</th><th>Ties</th><th>Home win %</th></tr></thead>
      <tbody>
{rows}
      </tbody>
      <tfoot><tr><td>1999&ndash;2025</td><td>{total_games:,}</td><td>{total_wins:,}</td><td>{int(full['ties'].sum())}</td><td>{overall}%</td></tr></tfoot>
    </table>
  </div>

  <footer>
    Source: nflverse, games.csv (<a href="https://github.com/nflverse/nfldata">nflverse/nfldata</a>).
    The 2026 season is in progress and excluded.
    Recreate this page: <code>python src/build_dashboard.py</code> — it reads
    <code>data/home_win_pct_by_season.csv</code> and writes this file.
    Compute the numbers from scratch: <code>python src/compute_home_win_pct.py</code>.
  </footer>
</div>
</body>
</html>
"""

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        f.write(html)
    print(f"wrote {OUT_PATH} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
