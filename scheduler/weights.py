"""Dynamic Weight Injection: policy action -> CP-SAT soft-term weights.

Actions live in [-1, 1]^N (the natural range for PPO/SAC); they are mapped
log-uniformly onto [W_MIN, W_MAX] so the policy can express ratios of ~100x
between terms. The solver itself turns these floats into integer coefficients.
"""
import numpy as np

from . import config as C

_LO, _HI = np.log(C.W_MIN), np.log(C.W_MAX)


def action_to_weights(action) -> np.ndarray:
    a = np.clip(np.asarray(action, dtype=float), -1, 1)
    return np.exp(_LO + (a + 1) / 2 * (_HI - _LO))


def weights_to_action(w) -> np.ndarray:
    w = np.clip(np.asarray(w, dtype=float), C.W_MIN, C.W_MAX)
    return 2 * (np.log(w) - _LO) / (_HI - _LO) - 1
