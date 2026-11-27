"""Summarise filled real-user log sheets (real_user/logs/*.csv).

    python -m real_user.analyze_logs
Prints per-person adherence, adherence by self-reported energy, skip reasons,
and the same diagnostic contrasts the state encoder uses in simulation.
"""
import glob
import os

import pandas as pd

rows = []
for f in sorted(glob.glob("real_user/logs/*_week*.csv")):
    d = pd.read_csv(f)
    d["person"] = os.path.basename(f).split("_week")[0]
    d["week"] = int(os.path.basename(f).split("_week")[1].split(".")[0])
    rows.append(d)
if not rows:
    raise SystemExit("no logs found in real_user/logs/")
df = pd.concat(rows)
df = df[df.completed.astype(str).str.strip().isin(["0", "1"])]
if df.empty:
    raise SystemExit("logs exist but no `completed` column has been filled in yet")
df["completed"] = df.completed.astype(int)
print("blocks logged:", len(df))
print(df.groupby(["person", "week"]).completed.agg(["mean", "count"]).rename(columns={"mean": "adherence"}))
if df.energy_1to5.notna().any():
    print(df.groupby("energy_1to5").completed.mean().rename("adherence by self-reported energy"))
print(df[df.completed == 0].reason_if_skipped.value_counts().head(10))
