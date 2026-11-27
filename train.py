"""Train the upper-level policy (PPO or SAC) on the simulated student population.

Usage:  python train.py ppo --steps 30000 --minutes 25
        python train.py sac --steps 30000 --minutes 25
Outputs: models/<algo>.zip, results/train_<algo>.monitor.csv
"""
import argparse
import os
import time

from stable_baselines3 import PPO, SAC
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env import SubprocVecEnv, VecMonitor

import torch

from scheduler.gym_env import StudySchedulingEnv

torch.set_num_threads(2)   # leave cores for the CP-SAT solves


class WallClock(BaseCallback):
    def __init__(self, minutes):
        super().__init__()
        self.deadline = time.time() + minutes * 60

    def _on_step(self):
        return time.time() < self.deadline


def make(seed):
    return lambda: StudySchedulingEnv(seed=seed)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("algo", choices=["ppo", "sac"])
    ap.add_argument("--steps", type=int, default=30000)
    ap.add_argument("--minutes", type=float, default=25)
    ap.add_argument("--envs", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    os.makedirs("models", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    base = (10_000 if a.algo == "ppo" else 20_000) + (5_000 if a.resume else 0)      # disjoint training seeds; eval uses 900_000+
    env = SubprocVecEnv([make(base + i) for i in range(a.envs)])
    env = VecMonitor(env, filename=f"results/train_{a.algo}{a.tag}")

    if a.resume:
        # continue training an existing checkpoint (fresh seeds, same hyper-parameters)
        model = (PPO if a.algo == "ppo" else SAC).load(f"models/{a.algo}.zip", env=env, device="cpu")
    elif a.algo == "ppo":
        model = PPO("MlpPolicy", env, n_steps=70, batch_size=140, n_epochs=10,
                    learning_rate=3e-4, gamma=0.95, gae_lambda=0.9, ent_coef=0.005,
                    policy_kwargs=dict(net_arch=[64, 64]), seed=a.seed, verbose=0)
    else:
        model = SAC("MlpPolicy", env, learning_starts=500, batch_size=128,
                    learning_rate=3e-4, gamma=0.95, buffer_size=50_000,
                    policy_kwargs=dict(net_arch=[64, 64]), seed=a.seed, verbose=0)

    t0 = time.time()
    model.learn(total_timesteps=a.steps, callback=WallClock(a.minutes), reset_num_timesteps=not a.resume)
    model.save(f"models/{a.algo}")
    print(f"{a.algo}: {model.num_timesteps} steps in {(time.time()-t0)/60:.1f} min")
    env.close()
