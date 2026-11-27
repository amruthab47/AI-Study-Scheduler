"""Stress test for the CP-SAT layer: random weeks x random weight vectors.

Checks that every returned schedule passes the independent hard-constraint
verifier, that over-subscribed weeks are reported as shortfall rather than
infeasible, and that different weights actually produce different schedules.
Run:  python -m tests.test_solver
"""
import numpy as np

from scheduler import config as C
from scheduler.solver import WeekInstance, solve_week, check_hard_constraints


def random_instance(rng, overload=False):
    S = rng.integers(4, C.MAX_SUBJECTS + 1)
    class_mask = np.zeros((C.DAYS, C.SLOTS), bool)
    for d in range(5):                                    # weekday classes
        for t in rng.choice(C.SLOTS - 4, size=rng.integers(3, 6), replace=False):
            class_mask[d, t] = True
    req = rng.integers(2, 7 if not overload else 14, size=S)
    hours = np.arange(C.SLOTS) + C.START_HOUR
    peak = rng.choice([10, 19])
    energy = np.tile(np.exp(-((hours - peak) / 4.0) ** 2), (C.DAYS, 1))
    return WeekInstance(
        difficulty=rng.uniform(0.2, 1.0, S),
        required=req,
        deadline_day=rng.integers(2, C.DAYS, size=S),
        urgency=rng.uniform(0, 1, S),
        class_mask=class_mask,
        energy=energy,
        procrastination=float(rng.uniform()),
    )


def main():
    rng = np.random.default_rng(0)
    times, n, shortfall_weeks, distinct = [], 0, 0, 0
    for i in range(40):
        inst = random_instance(rng, overload=(i % 4 == 0))
        scheds = []
        for w in (C.STATIC_WEIGHTS, rng.uniform(C.W_MIN, C.W_MAX, C.N_WEIGHTS),
                  [C.W_MAX] + [C.W_MIN] * (C.N_WEIGHTS - 1)):
            r = solve_week(inst, w)
            assert r.status in ("OPTIMAL", "FEASIBLE"), r.status
            errs = check_hard_constraints(inst, r.schedule)
            assert not errs, errs
            placed = np.array([(r.schedule == s).sum() for s in range(len(inst.required))])
            assert np.all(placed + r.shortfall >= inst.required)
            times.append(r.solve_time)
            scheds.append(r.schedule)
            n += 1
            shortfall_weeks += int(r.shortfall.sum() > 0)
        distinct += int(any(not np.array_equal(scheds[0], s) for s in scheds[1:]))
    times = np.array(times)
    print(f"solves: {n}, all hard constraints satisfied")
    print(f"weeks with reported shortfall (overloaded): {shortfall_weeks}")
    print(f"instances where weights changed the schedule: {distinct}/40")
    print(f"solve time mean {times.mean()*1000:.0f} ms, p95 {np.percentile(times,95)*1000:.0f} ms")


if __name__ == "__main__":
    main()
