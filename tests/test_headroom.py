"""Sanity check: is there headroom for adaptive weights over static weights?

For a few students, compare naive, static weights, and the best of several
fixed weight vectors chosen per student (an oracle a learned policy can aim for).
Run:  python -m tests.test_headroom
"""
from multiprocessing import Pool

import numpy as np

from scheduler import config as C
from scheduler.baselines import naive_schedule
from scheduler.feedback import reward, week_metrics
from scheduler.solver import solve_week, check_hard_constraints
from scheduler.student_env import StudentSim, sample_profile

CANDIDATES = [C.STATIC_WEIGHTS] + [list(w) for w in
              np.exp(np.random.default_rng(7).uniform(np.log(0.1), np.log(10), (7, C.N_WEIGHTS)))]


def run(student_seed, policy):
    prof = sample_profile(np.random.default_rng(student_seed))
    sim = StudentSim(prof, np.random.default_rng(student_seed + 999))
    R, adh, miss, due = 0, [], 0, 0
    while not sim.done():
        inst = sim.week_instance()
        if policy == "naive":
            sched = naive_schedule(inst)
        else:
            sched = solve_week(inst, policy).schedule
            assert not check_hard_constraints(inst, sched)
        out = sim.execute(sched, inst)
        R += reward(out, int(inst.required.sum()))
        m = week_metrics(out)
        adh.append(m["adherence"]); miss += m["deadlines_missed"]; due += m["deadlines_due"]
    return R, np.mean(adh), miss / max(due, 1)


def job(args):
    seed, k = args
    return seed, k, run(seed, "naive" if k == -1 else CANDIDATES[k])


if __name__ == "__main__":
    seeds = range(100, 108)
    jobs = [(s, k) for s in seeds for k in range(-1, len(CANDIDATES))]
    with Pool(10) as p:
        res = p.map(job, jobs)
    table = {}
    for s, k, r in res:
        table.setdefault(s, {})[k] = r
    agg = {"naive": [], "static": [], "oracle": []}
    for s in seeds:
        t = table[s]
        best = max(range(len(CANDIDATES)), key=lambda k: t[k][0])
        agg["naive"].append(t[-1]); agg["static"].append(t[0]); agg["oracle"].append(t[best])
        print(s, "naive R=%.2f static R=%.2f oracle R=%.2f (cand %d)" % (t[-1][0], t[0][0], t[best][0], best))
    for k, v in agg.items():
        v = np.array(v)
        print(f"{k:7s} return {v[:,0].mean():6.2f}  adherence {v[:,1].mean():.3f}  miss-rate {v[:,2].mean():.3f}")
