"""Baselines for evaluation.

naive_schedule : equal round-robin blocks in the earliest free slots, total hours
                 equal to the week's requirement but ignoring which subject needs
                 them, deadlines and student traits (a typical hand-made timetable).
static weights : the same CP-SAT solver with config.STATIC_WEIGHTS every week.
"""
import numpy as np

from . import config as C
from .solver import WeekInstance


def naive_schedule(inst: WeekInstance) -> np.ndarray:
    S = len(inst.difficulty)
    total = int(inst.required.sum())
    sched = -np.ones((C.DAYS, C.SLOTS), dtype=int)
    per_day = int(np.ceil(total / C.DAYS))
    placed, s = 0, 0
    for d in range(C.DAYS):
        today = 0
        for t in range(C.SLOTS):
            if placed >= total or today >= min(per_day, C.DAILY_CAP):
                break
            if inst.class_mask[d, t]:
                continue
            sched[d, t] = s
            s = (s + 1) % S
            placed += 1
            today += 1
    return sched
