"""Evaluation Module.

Runs every configuration on the same held-out simulated students, with common
random numbers (same profile and same execution RNG seed per student), and
writes one row per (config, student, week) to results/eval_weeks.csv.

Configurations
  naive   : equal round-robin timetable, no solver, no adaptation
  static  : CP-SAT + hand-tuned static weights
  random  : CP-SAT + random weights each week (ablation: is learning needed?)
  ppo/sac : CP-SAT + learned bi-level policy

Usage:  python evaluate.py --students 150
"""
import argparse
import json
import os
from multiprocessing import Pool

import numpy as np
import pandas as pd

from scheduler import config as C
from scheduler.baselines import naive_schedule
from scheduler.encoder import encode
from scheduler.feedback import reward, week_metrics
from scheduler.solver import check_hard_constraints, solve_week
from scheduler.student_env import StudentSim, sample_profile
from scheduler.weights import action_to_weights

EVAL_BASE = 900_000
_models = {}


def _init(algos, model_dir="models", base=900_000):
    global EVAL_BASE
    EVAL_BASE = base
    import torch
    torch.set_num_threads(1)   # avoid oversubscribing cores across worker processes
    from stable_baselines3 import PPO, SAC
    for a in algos:
        if os.path.exists(f"{model_dir}/{a}.zip"):
            _models[a] = (PPO if a == "ppo" else SAC).load(f"{model_dir}/{a}.zip", device="cpu")


def run_episode(args):
    cfg, sid = args
    prof = sample_profile(np.random.default_rng(EVAL_BASE + sid))
    sim = StudentSim(prof, np.random.default_rng(EVAL_BASE + sid + 50_000))
    wrng = np.random.default_rng(EVAL_BASE + sid + 77_000)
    rows, schedules = [], []
    while not sim.done():
        inst = sim.week_instance()
        density = sim.deadline_density(1)
        w, st, tsolve, short = None, "-", 0.0, 0
        if cfg == "naive":
            sched = naive_schedule(inst)
        else:
            if cfg == "static":
                w = np.array(C.STATIC_WEIGHTS)
            elif cfg == "random":
                w = action_to_weights(wrng.uniform(-1, 1, C.N_WEIGHTS))
            else:
                act, _ = _models[cfg].predict(encode(sim, inst), deterministic=True)
                w = action_to_weights(act)
            res = solve_week(inst, w)
            sched, st, tsolve, short = res.schedule, res.status, res.solve_time, int(res.shortfall.sum())
        hard_ok = cfg == "naive" or not check_hard_constraints(inst, sched)
        out = sim.execute(sched, inst)
        m = week_metrics(out)
        rows.append(dict(config=cfg, student=sid, week=out["week"], density_now=density,
                         reward=reward(out, int(inst.required.sum())),
                         required=int(inst.required.sum()), solve_time=tsolve, status=st,
                         shortfall=short, hard_ok=hard_ok,
                         weights=json.dumps(None if w is None else [round(float(v), 3) for v in w]),
                         procrastination=prof.procrastination, energy_sens=prof.energy_sens,
                         fatigue_sens=prof.fatigue_sens, overload_sens=prof.overload_sens,
                         completion_fracs=json.dumps([round(f, 3) for f in out["completion_fracs"]]),
                         **m))
        schedules.append(sched)
    return rows, (cfg, sid, np.array(schedules), prof.class_mask)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--students", type=int, default=150)
    ap.add_argument("--configs", default="naive,static,random,ppo,sac")
    ap.add_argument("--procs", type=int, default=10)
    ap.add_argument("--base", type=int, default=900_000, help="student seed base (800_000 = validation)")
    ap.add_argument("--models", default="models")
    ap.add_argument("--out", default="results/eval_weeks.csv")
    a = ap.parse_args()
    cfgs = a.configs.split(",")
    jobs = [(c, s) for s in range(a.students) for c in cfgs]
    with Pool(a.procs, initializer=_init, initargs=([c for c in cfgs if c in ("ppo", "sac")], a.models, a.base)) as p:
        out = p.map(run_episode, jobs, chunksize=2)
    df = pd.DataFrame([r for rows, _ in out for r in rows])
    os.makedirs("results", exist_ok=True)
    df.to_csv(a.out, index=False)
    if a.out != "results/eval_weeks.csv":
        print(df.groupby("config")[["adherence", "reward"]].mean()); raise SystemExit
    # keep example schedules of student 0 for the figures
    np.savez("results/sample_schedules.npz",
             **{f"{c}_{s}": sch for _, (c, s, sch, _) in out if s == 0},
             class_mask=[cm for _, (c, s, _, cm) in out if s == 0][0])
    print(df.groupby("config")[["adherence", "miss_rate", "balance_std", "reward", "solve_time"]].mean())
    print("hard-constraint violations:", int((~df["hard_ok"].astype(bool)).sum()))
