"""Upper-level MDP as a Gymnasium environment.

state  : encoded student state at the start of a week
action : weight vector in [-1, 1]^5 (mapped by weights.action_to_weights)
step   : CP-SAT solves the week with those weights (black box), the simulated
         student executes it, reward comes from feedback.reward
episode: one 14-week semester for one sampled student
"""
import gymnasium as gym
import numpy as np

from . import config as C
from .encoder import OBS_DIM, encode
from .feedback import reward, week_metrics
from .solver import solve_week
from .student_env import StudentSim, sample_profile
from .weights import action_to_weights


class StudySchedulingEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, seed=None):
        super().__init__()
        self.observation_space = gym.spaces.Box(-5, 5, (OBS_DIM,), np.float32)
        self.action_space = gym.spaces.Box(-1, 1, (C.N_WEIGHTS,), np.float32)
        self._rng = np.random.default_rng(seed)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        profile = (options or {}).get("profile") or sample_profile(self._rng)
        self.sim = StudentSim(profile, self._rng)
        self.inst = self.sim.week_instance()
        return encode(self.sim, self.inst), {}

    def step(self, action):
        w = action_to_weights(action)
        res = solve_week(self.inst, w)
        out = self.sim.execute(res.schedule, self.inst)
        r = reward(out, int(self.inst.required.sum()))
        info = dict(week_metrics(out), weights=w, solve_time=res.solve_time,
                    status=res.status, shortfall=int(res.shortfall.sum()))
        terminated = self.sim.done()
        if not terminated:
            self.inst = self.sim.week_instance()
        return encode(self.sim, self.inst), r, terminated, False, info
