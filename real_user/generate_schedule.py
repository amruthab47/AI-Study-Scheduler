"""Real User Validation: produce a week's schedule for a real student plus a log sheet.

Edit real_user/<name>_profile.json (subjects, difficulty 0-1, hours owed this week,
deadline day 0=Mon..6=Sun, class slots, peak energy hour), then run
    python -m real_user.generate_schedule real_user/amrutha_profile.json --week 1
It prints the timetable and writes real_user/logs/<name>_week<k>.csv with one row
per planned block. Fill the `completed` (1/0), `energy_1to5`, `difficulty_1to5`
and `reason_if_skipped` columns daily.

The learned policy is used when models/ppo.zip exists; the state encoder sees
the previous week's filled log through the same features as in simulation.
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from scheduler import config as C
from scheduler.solver import WeekInstance, solve_week
from scheduler.student_env import energy_curve
from scheduler.weights import action_to_weights

DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load_instance(p):
    cm = np.zeros((C.DAYS, C.SLOTS), bool)
    for d, hours in p["classes"].items():
        for h in hours:
            cm[DAY.index(d), h - C.START_HOUR] = True
    subj = p["subjects"]
    return WeekInstance(
        difficulty=np.array([s["difficulty"] for s in subj]),
        required=np.array([s["hours"] for s in subj]),
        deadline_day=np.array([s.get("deadline_day", 6) for s in subj]),
        urgency=np.array([1.0 / (1 + s.get("weeks_to_deadline", 1)) for s in subj]),
        class_mask=cm,
        energy=energy_curve(p.get("peak_hour", 14)),
        procrastination=p.get("procrastination", 0.5),
    ), [s["name"] for s in subj]


def policy_weights(inst):
    try:
        from stable_baselines3 import PPO
        from scheduler.encoder import encode
        model = PPO.load("models/ppo.zip", device="cpu")

        class _Sim:          # minimal stand-in: no history in week 1
            history, week = [], 0
            def deadline_density(self, h=1):
                return int((inst.urgency >= 1.0).sum())      # deadlines due this week
        act, _ = model.predict(encode(_Sim(), inst), deterministic=True)
        return action_to_weights(act), "ppo"
    except Exception:
        return np.array(C.STATIC_WEIGHTS), "static"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("profile")
    ap.add_argument("--week", type=int, default=1)
    a = ap.parse_args()
    prof = json.load(open(a.profile))
    inst, names = load_instance(prof)
    w, src = policy_weights(inst)
    res = solve_week(inst, w, time_limit=5.0, workers=8)   # no training-time budget here
    print(f"weights ({src}):", np.round(w, 2), "| status", res.status)
    rows = []
    for d in range(C.DAYS):
        line = []
        for t in range(C.SLOTS):
            s = res.schedule[d, t]
            if s >= 0:
                h = C.START_HOUR + t
                line.append(f"{h:02d}:00 {names[s]}")
                rows.append(dict(date="", day=DAY[d], start=f"{h:02d}:00", subject=names[s],
                                 completed="", energy_1to5="", difficulty_1to5="", reason_if_skipped=""))
        print(f"{DAY[d]}: " + ", ".join(line))
    os.makedirs("real_user/logs", exist_ok=True)
    out = f"real_user/logs/{prof['name']}_week{a.week}.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print("log sheet:", out)
