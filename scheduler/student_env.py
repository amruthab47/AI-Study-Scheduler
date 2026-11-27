"""Simulated Student Environment.

A synthetic student has 4-6 subjects, each with a difficulty and 2-3 deadlines
(assignments / exams) spread over a 14-week semester with deliberate crunch
weeks. Hidden behavioural traits govern how likely each planned hour is to be
completed:

  energy_sens   how much a low-energy slot hurts completion
  fatigue_sens  how much back-to-back hours of one subject hurt (grows with p)
  overload_sens how much long study days hurt
  switch_sens   cost of juggling many subjects in one day
  procrastination p : sessions for far-away deadlines are skipped more often

Because different students are hurt by different things, no single static
weight vector is best for everyone, which is the gap the RL agent targets.
"""
from dataclasses import dataclass

import numpy as np

from . import config as C
from .solver import WeekInstance


@dataclass
class Deadline:
    week: int
    day: int
    hours: int


@dataclass
class StudentProfile:
    n_subjects: int
    difficulty: np.ndarray
    procrastination: float
    energy_sens: float
    fatigue_sens: float
    overload_sens: float
    switch_sens: float
    peak_hour: float
    class_mask: np.ndarray        # (D, T), same every week
    deadlines: list               # per subject: list[Deadline]


def sample_profile(rng: np.random.Generator) -> StudentProfile:
    S = int(rng.integers(4, C.MAX_SUBJECTS + 1))
    p = float(rng.uniform(0, 1))
    class_mask = np.zeros((C.DAYS, C.SLOTS), bool)
    for d in range(5):
        n = int(rng.integers(3, 6))
        start = int(rng.integers(0, 3))
        class_mask[d, start:start + n] = True                 # morning/mid-day class block
        if rng.uniform() < 0.4:
            lab = int(rng.integers(6, 9))
            class_mask[d, lab:lab + 2] = True                 # occasional afternoon lab

    crunch = sorted(rng.choice(np.arange(4, C.WEEKS_PER_SEMESTER), size=2, replace=False))
    deadlines = []
    for s in range(S):
        items = []
        for _ in range(int(rng.integers(2, 4))):
            if rng.uniform() < 0.6:   # most deadlines fall in a crunch week (clustering)
                wk = int(min(C.WEEKS_PER_SEMESTER - 1, rng.choice(crunch) + rng.integers(0, 2)))
            else:
                wk = int(rng.integers(2, C.WEEKS_PER_SEMESTER))
            items.append(Deadline(wk, int(rng.integers(0, C.DAYS)), int(rng.integers(6, 16))))
        items.sort(key=lambda z: (z.week, z.day))
        deadlines.append(items)

    return StudentProfile(
        n_subjects=S,
        difficulty=rng.uniform(0.2, 1.0, S),
        procrastination=p,
        energy_sens=float(rng.uniform(0.2, 1.6)),
        fatigue_sens=float(np.clip(0.3 + 1.2 * p + rng.normal(0, 0.3), 0.05, 2.0)),
        overload_sens=float(rng.uniform(0.1, 1.5)),
        switch_sens=float(rng.uniform(0.0, 1.0)),
        peak_hour=float(rng.choice([10.0, 14.0, 19.0]) + rng.normal(0, 1.0)),
        class_mask=class_mask,
        deadlines=deadlines,
    )


def energy_curve(peak_hour: float) -> np.ndarray:
    hours = np.arange(C.SLOTS) + C.START_HOUR + 0.5
    e = 0.25 + 0.75 * np.exp(-((hours - peak_hour) / 4.0) ** 2)
    return np.tile(e, (C.DAYS, 1))


class StudentSim:
    """Steps one week at a time; holds the student's semester state."""

    def __init__(self, profile: StudentProfile, rng: np.random.Generator):
        self.pr = profile
        self.rng = rng
        self.energy = energy_curve(profile.peak_hour)
        self.week = 0
        self.idx = [0] * profile.n_subjects                     # current deadline per subject
        self.remaining = np.array([d[0].hours if d else 0 for d in profile.deadlines], float)
        self.total_deadlines = sum(len(d) for d in profile.deadlines)
        self.history = []                                       # list of weekly outcome dicts

    # ------------------------------------------------------------------
    def done(self) -> bool:
        return self.week >= C.WEEKS_PER_SEMESTER

    def current_deadline(self, s):
        items = self.pr.deadlines[s]
        return items[self.idx[s]] if self.idx[s] < len(items) else None

    def week_instance(self) -> WeekInstance:
        S = self.pr.n_subjects
        req = np.zeros(S, int)
        dday = np.full(S, C.DAYS - 1, int)
        urg = np.zeros(S)
        for s in range(S):
            dl = self.current_deadline(s)
            if dl is None or self.remaining[s] <= 0:
                continue
            weeks_left = dl.week - self.week
            if weeks_left <= 0:
                req[s] = int(np.ceil(self.remaining[s]))
                dday[s] = dl.day if weeks_left == 0 else C.DAYS - 1
            else:
                req[s] = int(np.ceil(self.remaining[s] / (weeks_left + 1)))
            urg[s] = 1.0 / (1.0 + max(weeks_left, 0))
        return WeekInstance(
            difficulty=self.pr.difficulty.copy(),
            required=np.minimum(req, 14),
            deadline_day=dday,
            urgency=urg,
            class_mask=self.pr.class_mask.copy(),
            energy=self.energy.copy(),
            procrastination=self.pr.procrastination,
        )

    def deadline_density(self, horizon=1) -> int:
        """Number of deadlines falling in the next `horizon` weeks (incl. this one)."""
        return sum(1 for items in self.pr.deadlines for dl in items
                   if self.week <= dl.week < self.week + horizon)

    # ------------------------------------------------------------------
    def execute(self, schedule: np.ndarray, inst: WeekInstance) -> dict:
        """Student attempts the week's schedule. Returns a per-block log + summary."""
        pr, rng = self.pr, self.rng
        blocks, missed_deadlines, partial = [], 0, []
        daily_done = np.zeros(C.DAYS)
        daily_energy = []
        for d in range(C.DAYS):
            mood = rng.normal(0, 0.3)
            e_today = np.clip(self.energy[d] + rng.normal(0, 0.08, C.SLOTS), 0, 1)
            daily_energy.append(float(e_today.mean()))
            hours_today, seen, prev, run = 0, set(), -1, 0
            for t in range(C.SLOTS):
                s = int(schedule[d, t])
                if s < 0:
                    prev, run = -1, 0
                    continue
                run = run + 1 if s == prev else 0
                seen.add(s)
                e = e_today[t]
                z = (1.6 + mood
                     + pr.energy_sens * 3.0 * (e - 0.55)
                     - 1.2 * pr.difficulty[s] * (1 - e)
                     - pr.fatigue_sens * 1.0 * run
                     - pr.overload_sens * 0.6 * max(0, hours_today - 3)
                     - pr.switch_sens * 0.35 * (len(seen) - 1)
                     - 1.5 * pr.procrastination * (1 - inst.urgency[s]))
                p_ok = 1 / (1 + np.exp(-z))
                ok = rng.uniform() < p_ok
                blocks.append(dict(day=d, slot=t, subject=s, done=bool(ok), p=float(p_ok), run=run,
                                   exp_energy=float(self.energy[d, t]), load_before=hours_today))
                if ok:
                    self.remaining[s] = max(0.0, self.remaining[s] - 1)
                    daily_done[d] += 1
                hours_today += 1
                prev = s
            # deadlines due at the end of day d of this week
            for s in range(pr.n_subjects):
                dl = self.current_deadline(s)
                while dl is not None and (dl.week < self.week or (dl.week == self.week and dl.day == d)):
                    frac = 1 - self.remaining[s] / dl.hours
                    partial.append(frac)
                    if frac < 0.8:
                        missed_deadlines += 1
                    self.idx[s] += 1
                    nxt = self.current_deadline(s)
                    self.remaining[s] = nxt.hours if nxt else 0
                    dl = nxt

        planned = len(blocks)
        done = sum(b["done"] for b in blocks)
        out = dict(
            week=self.week,
            blocks=blocks,
            planned=planned,
            completed=done,
            adherence=done / planned if planned else 1.0,
            expected_adherence=float(np.mean([b["p"] for b in blocks])) if planned else 1.0,
            expected_completed=float(sum(b["p"] for b in blocks)),
            deadlines_due=len(partial),
            deadlines_missed=missed_deadlines,
            completion_fracs=partial,
            daily_done=daily_done,
            daily_planned=(schedule >= 0).sum(axis=1),
            mean_energy=float(np.mean(daily_energy)),
            density=self.deadline_density(),
        )
        self.history.append(out)
        self.week += 1
        return out
