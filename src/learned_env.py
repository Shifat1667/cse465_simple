"""
MODULE 3 - The learned (imagined) environment.

This is a game that exists only inside the neural network. Every `step(action)` calls the
trained World Model to predict the next frame and the reward. NO Atari emulator is used.

Two versions of the same thing:
  * BatchedLearnedEnv - runs many imagined games at once as one big tensor (FAST; used for PPO)
  * LearnedAtariEnv   - a standard single-game gymnasium.Env wrapper (same logic, for
                        compatibility / demonstration; passes gymnasium's env checker)

Design choices (following the paper):
  * Imagined games START from real states sampled from the collected dataset.
  * Imagined games are SHORT (horizon = 50 steps) because prediction errors accumulate.
  * Invalid predictions: NaN/inf pixels are replaced, pixel values are clipped to [0,255],
    rewards are always one of {-1,0,+1}. In the single-env version a NaN prediction ends the
    episode early (terminated=True).
"""
import gymnasium as gym
import numpy as np
import torch

from config import FRAME_STACK, IMG_SIZE


class BatchedLearnedEnv:
    fresh_start_each_rollout = True     # PPO calls reset() before every rollout

    def __init__(self, model, buffer, n_envs, horizon, device, n_actions):
        self.model, self.buffer = model, buffer
        self.n_envs, self.horizon, self.device = n_envs, horizon, device
        self.n_actions = n_actions
        self.finished_returns = []
        self.model.eval()
        self.obs = None

    def reset(self):
        if self.obs is not None:
            self.finished_returns += self.ep_ret.tolist()
        self.obs = self.buffer.sample_start_states(self.n_envs, self.device)
        self.ep_ret = np.zeros(self.n_envs)
        self.t = 0
        return self.obs

    @torch.no_grad()
    def step(self, actions):
        frame, reward, _ = self.model.imagine(self.obs, actions)
        self.obs = torch.cat([self.obs[:, 1:], frame], 1)
        self.ep_ret += reward.cpu().numpy()
        self.t += 1
        dones = torch.zeros(self.n_envs, device=self.device)   # time-limit handled by PPO bootstrapping
        return self.obs, reward.float(), dones

    def pop_episode_returns(self):
        if self.obs is not None and self.t > 0:
            self.finished_returns += self.ep_ret.tolist()
            self.ep_ret = np.zeros(self.n_envs)
        r, self.finished_returns = self.finished_returns, []
        return r


class LearnedAtariEnv(gym.Env):
    """Single imagined game with the standard Gymnasium API."""
    metadata = {"render_modes": []}

    def __init__(self, model, buffer, n_actions, horizon=50, device="cpu"):
        super().__init__()
        self.model, self.buffer, self.horizon, self.device = model, buffer, horizon, device
        self.action_space = gym.spaces.Discrete(n_actions)
        self.observation_space = gym.spaces.Box(0, 255, (FRAME_STACK, IMG_SIZE, IMG_SIZE), np.uint8)
        self.model.eval()
        self.rng = np.random.RandomState(0)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.rng = np.random.RandomState(seed)
        self.obs = self.buffer.sample_start_states(1, self.device, self.rng)
        self.t = 0
        return self.obs[0].cpu().numpy(), {}

    @torch.no_grad()
    def step(self, action):
        a = torch.tensor([int(action)], device=self.device)
        out = self.model(self.obs.float() / 255.0, a)
        invalid = not bool(torch.isfinite(out["pred"]).all())
        frame, reward, _ = self.model.imagine(self.obs, a)
        self.obs = torch.cat([self.obs[:, 1:], frame], 1)
        self.t += 1
        return (self.obs[0].cpu().numpy(), float(reward.item()), invalid,
                self.t >= self.horizon, {"invalid_prediction": invalid})
