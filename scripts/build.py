import csv, math, os
from collections import defaultdict

CSV_PATH = "data/metakookverse_scores.csv"
OUT_DIR = "site"
OUT_HTML = os.path.join(OUT_DIR, "index.html")

def to_float(x):
    x = (x or "").strip()
    if x == "":
        return 0.0
    try:
        return float(x)
    except ValueError:
        return 0.0

# Read CSV: expects columns like: team, bells, margies, raglan, ... , Total (optional)
rows = []
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

# Determine event columns (everything except team + optional Total)
if not rows:
    raise SystemExit("No rows found in CSV")

fieldnames = rows[0].keys()
event_cols = [c for c in fieldnames if c.lower() not in ("team", "total")]

standings = []
for r in rows:
    team = (r.get("team") or "").strip()
    scores = [(col, to_float(r.get(col))) for col in event_cols]

    # Drop lowest event score (ties: drops one of the lowest)
    sorted_scores = sorted(scores, key=lambda x: x[1])
    dropped = sorted_scores[0]
    kept = sorted_scores[1:]
    kept_total = sum(s for _, s in kept)

    standings.append({
        "team": team,
        "kept_total": kept_total,
        "dropped_event": dropped[0],
        "dropped_score": dropped[1],
        "scores": dict(scores),
    })

standings.sort(key=lambda x: x["kept_total"], reverse=True)

os.makedirs(OUT_DIR, exist_ok=True)

def fmt(x):
    return f"{x:.2f}"

# Build a simple HTML table
headers = ["Rank", "Team", "Total (drop lowest)", "Dropped event", "Dropped score"] + event_cols

html = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Metakookverse Standings</title>
  <style>
    body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; padding: 24px; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; }}
    th {{ background: #f6f6f6; text-align: left; position: sticky; top: 0; }}
    .num {{ text-align: right; }}
  </style>
</head>
<body>
  <h1>Metakookverse Standings</h1>
  <p>Each team’s lowest single event score is dropped.</p>
  <table>
    <thead>
      <tr>
        {''.join(f"<th>{h}</th>" for h in headers)}
      </tr>
    </thead>
    <tbody>
"""

for i, s in enumerate(standings, start=1):
    row = [
        str(i),
        s["team"],
        fmt(s["kept_total"]),
        s["dropped_event"],
        fmt(s["dropped_score"]),
    ]
    for col in event_cols:
        row.append(fmt(s["scores"].get(col, 0.0)))

    html += "<tr>" + "".join(
        f"<td class='num'>{cell}</td>" if j != 1 else f"<td>{cell}</td>"
        for j, cell in enumerate(row)
    ) + "</tr>\n"

html += """    </tbody>
  </table>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Wrote {OUT_HTML}")
