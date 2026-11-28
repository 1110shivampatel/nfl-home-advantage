"""Build the repo dashboard: a self-contained HTML page from the CSV.

Reads data/home_win_pct_by_season.csv and writes dashboard/index.html,
with the season data embedded as JSON and a Chart.js line chart.
Regenerate any time the data changes:

    python src/build_dashboard.py

Then open dashboard/index.html in a browser (or serve it with GitHub Pages).
"""

import json
import os

import pandas as pd

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(REPO_DIR, "data", "home_win_pct_by_season.csv")
OUT_PATH = os.path.join(REPO_DIR, "dashboard", "index.html")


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

    rows = "\n".join(
        f"""<tr class="{'peak' if s == int(peak['season']) else 'low' if s == int(low['season']) else ''}">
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  :root {{ --cream: #f7f1e3; --ink: #1f1d17; --muted: #5a564a; --green: #1b6b4a;
          --amber: #d97706; --red: #b3402a; --card: #fffdf7; --line: #e3dcc8; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--cream); color: var(--ink);
         font-family: Inter, -apple-system, "Segoe UI", sans-serif; }}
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
  .chart-box {{ position: relative; height: 340px; }}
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
    <div class="kpi amber"><div class="num">{float(peak['home_win_pct']):.1f}%</div><div class="lbl">Peak, {int(peak['season'])} — the best home season</div></div>
    <div class="kpi red"><div class="num">{float(low['home_win_pct']):.1f}%</div><div class="lbl">Low, {int(low['season'])} — empty stadiums, the only season below 50%</div></div>
    <div class="kpi"><div class="num">{era_change:+.1f} pts</div><div class="lbl">Home win %, 1999&ndash;2003 ({early_avg}%) vs 2021&ndash;2025 ({late_avg}%)</div></div>
  </div>

  <div class="card">
    <h2>Home win % by season</h2>
    <p class="sub">Hover any point for the exact number. The dashed line is 50%, break even.</p>
    <div class="chart-box"><canvas id="chart"></canvas></div>
    <p class="note"><b>2003: {float(peak['home_win_pct']):.1f}%</b> — the peak. <b>2020: {float(low['home_win_pct']):.1f}%</b> — the stadiums were empty, and home-field advantage disappeared. Take the crowd out and the edge goes with it.</p>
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

<script>
const seasons = {json.dumps(seasons)};
const pcts = {json.dumps(pcts)};
new Chart(document.getElementById('chart'), {{
  type: 'line',
  data: {{
    labels: seasons,
    datasets: [
      {{ label: 'Home win %', data: pcts, borderColor: '#1b6b4a', backgroundColor: '#1b6b4a',
         borderWidth: 3, pointRadius: 4, pointBackgroundColor: '#f7f1e3', pointBorderWidth: 2,
         pointHoverRadius: 7, tension: 0.15 }},
      {{ label: 'Break even (50%)', data: seasons.map(() => 50), borderColor: '#8a8578',
         borderDash: [6, 6], borderWidth: 1.5, pointRadius: 0 }}
    ]
  }},
  options: {{
    responsive: true, maintainAspectRatio: false,
    interaction: {{ mode: 'index', intersect: false }},
    plugins: {{
      legend: {{ labels: {{ usePointStyle: true, font: {{ size: 13 }} }} }},
      tooltip: {{ callbacks: {{ label: (c) => c.dataset.label + ': ' + c.parsed.y.toFixed(1) + '%' }} }}
    }},
    scales: {{
      y: {{ min: 45, max: 65, ticks: {{ callback: (v) => v + '%' }} }},
      x: {{ grid: {{ display: false }} }}
    }}
  }}
}});
</script>
</body>
</html>
"""

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        f.write(html)
    print(f"wrote {OUT_PATH} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
