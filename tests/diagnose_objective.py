"""Diagnostic: greedy warm start vs CP-SAT static schedules on validation students.
Run:  python -m tests.diagnose_objective
"""
from multiprocessing import Pool

import numpy as np

from scheduler import config as C
from scheduler.feedback import reward
from scheduler.solver import greedy_schedule, solve_week
from scheduler.student_env import StudentSim, sample_profile


def run(a):
    seed, mode = a
    sim = StudentSim(sample_profile(np.random.default_rng(seed)), np.random.default_rng(seed + 1))
    R, b2b, heavy, adh = 0, [], [], []
    while not sim.done():
        inst = sim.week_instance()
        sch = greedy_schedule(inst) if mode == "greedy" else solve_week(inst, C.STATIC_WEIGHTS, workers=1).schedule
        load = (sch >= 0).sum(1)
        heavy.append(np.mean(load[load > 0] > 3) if (load > 0).any() else 0)
        b2b.append(sum(1 for d in range(7) for t in range(13) if sch[d, t] >= 0 and sch[d, t] == sch[d, t + 1]))
        out = sim.execute(sch, inst)
        adh.append(out["adherence"])
        R += reward(out, int(inst.required.sum()))
    return mode, R, np.mean(adh), np.mean(b2b), np.mean(heavy)


if __name__ == "__main__":
    with Pool(10) as p:
        res = p.map(run, [(800_000 + s, m) for s in range(20) for m in ["greedy", "static"]])
    for m in ["greedy", "static"]:
        r = np.array([x[1:] for x in res if x[0] == m])
        print(m, "return %.2f adherence %.3f back-to-back/week %.2f frac-days>3h %.2f" % tuple(r.mean(0)))
