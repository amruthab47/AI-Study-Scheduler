"""Student State Encoder: environment state -> fixed-length feature vector.

Besides workload and deadline features, it computes "diagnostic" adherence
contrasts from recent blocks (low- vs high-energy slots, back-to-back vs
isolated hours, heavy vs light days). These let the policy infer which hidden
trait is hurting this student without ever seeing the traits themselves.
"""
import numpy as np

from . import config as C

OBS_DIM = 9 + 3 * C.MAX_SUBJECTS


def _contrast(blocks, pred):
    a = [b["done"] for b in blocks if pred(b)]
    b = [b["done"] for b in blocks if not pred(b)]
    if len(a) < 2 or len(b) < 2:
        return 0.0
    return float(np.mean(b) - np.mean(a))   # > 0 means the condition hurts adherence


def encode(sim, inst) -> np.ndarray:
    hist = sim.history
    recent = hist[-3:]
    blocks = [b for h in recent for b in h["blocks"]]
    adh_last = hist[-1]["adherence"] if hist else 1.0
    adh_3 = float(np.mean([h["adherence"] for h in recent])) if recent else 1.0
    energy_trend = (hist[-1]["mean_energy"] - np.mean([h["mean_energy"] for h in hist])) if hist else 0.0

    feats = [
        adh_last,
        adh_3,
        _contrast(blocks, lambda b: b["exp_energy"] < 0.5),     # energy sensitivity
        _contrast(blocks, lambda b: b["run"] > 0),              # back-to-back fatigue
        _contrast(blocks, lambda b: b["load_before"] >= 3),     # overload sensitivity
        energy_trend * 5,
        sim.deadline_density(1) / 4.0,
        inst.required.sum() / (C.DAILY_CAP * C.DAYS),           # load ratio
        sim.week / C.WEEKS_PER_SEMESTER,
    ]
    pad = lambda v: np.pad(np.asarray(v, float), (0, C.MAX_SUBJECTS - len(v)))
    feats += list(pad(inst.required / 14.0))
    feats += list(pad(inst.urgency))
    feats += list(pad(inst.difficulty))
    return np.asarray(feats, dtype=np.float32)
