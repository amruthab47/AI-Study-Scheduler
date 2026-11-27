"""Lower level: weekly study timetable as a CP-SAT model.

Decision variable x[s, d, t] = 1 if subject s is studied in slot t of day d.

Hard constraints
  * class slots cannot be used for study
  * at most one study block per slot (no overlap)
  * at most DAILY_CAP study hours per day
  * each subject receives at most its required hours this week, and every
    required hour is placed before the subject's deadline unless the week is
    over-subscribed, in which case a heavily penalised slack absorbs the
    shortfall (so the model is always feasible and the shortfall is reported).

Soft objective (weighted by the upper-level policy)
  energy    : difficulty x (1 - energy) for each placed hour
  spacing   : back-to-back hours of the same subject, scaled by procrastination
  balance   : max daily load - min daily load
  urgency   : hours of urgent subjects placed late in the week
  switching : number of distinct subjects studied per day
  overload  : hours beyond COMFORT_HOURS on each day
"""
from dataclasses import dataclass, field
import time

import numpy as np
from ortools.sat.python import cp_model

from . import config as C


@dataclass
class WeekInstance:
    difficulty: np.ndarray      # (S,) in [0, 1]
    required: np.ndarray        # (S,) int hours owed this week
    deadline_day: np.ndarray    # (S,) int, last day index (0..6) hours may be placed
    urgency: np.ndarray         # (S,) in [0, 1], 1 = deadline imminent
    class_mask: np.ndarray      # (D, T) bool, True = class slot
    energy: np.ndarray          # (D, T) in [0, 1], expected energy level
    procrastination: float      # in [0, 1]


@dataclass
class SolveResult:
    schedule: np.ndarray        # (D, T) int, subject index or -1
    shortfall: np.ndarray       # (S,) unscheduled required hours
    status: str
    solve_time: float
    objective: float
    soft_values: dict = field(default_factory=dict)


def greedy_schedule(inst: WeekInstance) -> np.ndarray:
    """Feasible-by-construction schedule: earliest deadline first, each hour placed
    in the highest-energy free slot before the deadline, at most one hour of a
    subject per day where possible. Used as CP-SAT hint and as timeout fallback."""
    D, T = C.DAYS, C.SLOTS
    sched = -np.ones((D, T), dtype=int)
    load = np.zeros(D, dtype=int)
    for s in np.argsort(inst.deadline_day, kind="stable"):
        for _ in range(int(inst.required[s])):
            best, best_key = None, None
            for d in range(int(inst.deadline_day[s]) + 1):
                if load[d] >= C.DAILY_CAP:
                    continue
                for t in range(T):
                    if inst.class_mask[d, t] or sched[d, t] >= 0:
                        continue
                    key = ((sched[d] == s).sum(), load[d], -inst.energy[d, t])
                    if best_key is None or key < best_key:
                        best, best_key = (d, t), key
            if best is None:
                break
            sched[best] = s
            load[best[0]] += 1
    return sched


def solve_week(inst: WeekInstance, weights, time_limit=C.SOLVER_TIME_LIMIT,
               workers=C.SOLVER_WORKERS) -> SolveResult:
    w = np.clip(np.asarray(weights, dtype=float), 0.0, None)
    S, D, T = len(inst.difficulty), C.DAYS, C.SLOTS
    m = cp_model.CpModel()

    free = ~inst.class_mask
    x = {}
    for s in range(S):
        for d in range(D):
            for t in range(T):
                # no variable at all after the deadline => deadline ordering is structural
                if free[d, t] and inst.required[s] > 0 and d <= inst.deadline_day[s]:
                    x[s, d, t] = m.NewBoolVar(f"x{s}_{d}_{t}")

    def xs(s=None, d=None, t=None):
        return [v for (a, b, c), v in x.items()
                if (s is None or a == s) and (d is None or b == d) and (t is None or c == t)]

    # --- hard constraints -------------------------------------------------
    for d in range(D):
        for t in range(T):
            if xs(d=d, t=t):
                m.AddAtMostOne(xs(d=d, t=t))
    load = []
    for d in range(D):
        ld = m.NewIntVar(0, C.DAILY_CAP, f"load{d}")
        m.Add(ld == sum(xs(d=d)))
        load.append(ld)

    slack = []
    for s in range(S):
        req = int(inst.required[s])
        sl = m.NewIntVar(0, max(req, 0), f"slack{s}")
        slack.append(sl)
        if req <= 0:
            continue
        m.Add(sum(xs(s=s)) + sl == req)

    # --- soft terms -------------------------------------------------------
    k = C.COEF_SCALE
    energy_terms, urg_terms = [], []
    for (s, d, t), v in x.items():
        energy_terms.append(int(round(10 * inst.difficulty[s] * (1 - inst.energy[d, t]))) * v)
        urg_terms.append(int(round(10 * inst.urgency[s] * d / (D - 1))) * v)

    spacing_terms = []
    for (s, d, t), v in x.items():
        if (s, d, t + 1) in x:
            y = m.NewBoolVar(f"adj{s}_{d}_{t}")
            m.AddBoolOr([v.Not(), x[s, d, t + 1].Not(), y])   # y >= v + next - 1
            spacing_terms.append(y)
    spacing_coef = 10 * (0.5 + inst.procrastination)

    mx = m.NewIntVar(0, C.DAILY_CAP, "mx")
    mn = m.NewIntVar(0, C.DAILY_CAP, "mn")
    m.AddMaxEquality(mx, load)
    m.AddMinEquality(mn, load)

    # overload: study hours beyond a comfortable 3 h on a day (fatigue from long days)
    over = []
    for d in range(D):
        o = m.NewIntVar(0, C.DAILY_CAP, f"over{d}")
        m.Add(o >= load[d] - C.COMFORT_HOURS)
        over.append(o)

    switch_terms = []
    for s in range(S):
        for d in range(D):
            cell = xs(s=s, d=d)
            if cell:
                a = m.NewBoolVar(f"act{s}_{d}")
                m.AddMaxEquality(a, cell)
                switch_terms.append(a)

    soft = {
        "energy": sum(energy_terms),
        "spacing": sum(spacing_terms),
        "balance": mx - mn,
        "urgency": sum(urg_terms),
        "switching": sum(switch_terms),
        "overload": sum(over),
    }
    scale = {"energy": 1, "spacing": spacing_coef, "balance": 10, "urgency": 1, "switching": 10,
             "overload": 10}
    obj = C.SLACK_PENALTY * sum(slack)
    for i, name in enumerate(C.SOFT_TERMS):
        coef = int(round(k * w[i] * scale[name]))
        if coef:
            obj += coef * soft[name]
    m.Minimize(obj)

    hint = greedy_schedule(inst)
    for (s, d, t), v in x.items():
        m.AddHint(v, int(hint[d, t] == s))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_search_workers = workers
    t0 = time.perf_counter()
    st = solver.Solve(m)
    dt = time.perf_counter() - t0

    sched = -np.ones((D, T), dtype=int)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        # Time limit hit before any solution: fall back to the greedy schedule,
        # which satisfies every hard constraint by construction.
        placed = np.array([(hint == s).sum() for s in range(S)])
        return SolveResult(hint, inst.required - placed, "GREEDY_FALLBACK", dt, float("nan"))
    for (s, d, t), v in x.items():
        if solver.Value(v):
            sched[d, t] = s
    return SolveResult(
        schedule=sched,
        shortfall=np.array([solver.Value(v) for v in slack]),
        status=solver.StatusName(st),
        solve_time=dt,
        objective=solver.ObjectiveValue(),
        soft_values={n: float(solver.Value(e)) if not isinstance(e, int) else float(e)
                     for n, e in soft.items()},
    )


def check_hard_constraints(inst: WeekInstance, sched: np.ndarray) -> list:
    """Independent verifier; returns a list of violation strings (empty = feasible)."""
    errs = []
    if np.any((sched >= 0) & inst.class_mask):
        errs.append("study placed in class slot")
    daily = (sched >= 0).sum(axis=1)
    if np.any(daily > C.DAILY_CAP):
        errs.append(f"daily cap exceeded: {daily.tolist()}")
    for s in range(len(inst.difficulty)):
        placed = int((sched == s).sum())
        if placed > inst.required[s]:
            errs.append(f"subject {s} over-scheduled")
        late = int((sched[inst.deadline_day[s] + 1:] == s).sum())
        if late:
            errs.append(f"subject {s} has {late} h after its deadline")
    return errs
