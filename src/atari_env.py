"""
MODULE 1 - The real Atari environment.

We wrap the Gymnasium Atari game so that it:
  * turns the 210x160 colour screen into a small 64x64 grey image,
  * stacks the last 4 images together (so the agent can see motion),
  * uses fixed frame-skip 4 and NO random "sticky actions" (makes the game deterministic,
    which makes the world model's job easier - this is a documented simplification).
"""
from collections import deque

import cv2
import gymnasium as gym
import numpy as np
import torch
import ale_py

from config import GAMES, IMG_SIZE, FRAME_STACK, FRAME_SKIP

gym.register_envs(ale_py)


def process_frame(frame, crop):
    """(210,160) uint8 grey screen -> (64,64) uint8 image."""
    if crop is not None:
        frame = frame[crop[0]:crop[1]]
    return cv2.resize(frame, (IMG_SIZE, IMG_SIZE), interpolation=cv2.INTER_AREA)


class PreprocessedAtari(gym.Env):
    """One Atari game. Observation = (4, 64, 64) uint8 (the last 4 frames)."""
    metadata = {"render_modes": []}

    def __init__(self, game="Pong", seed=0, max_steps=None):
        super().__init__()
        cfg = GAMES[game]
        self.crop = cfg["crop"]
        self.env = gym.make(cfg["env_id"], obs_type="grayscale", frameskip=FRAME_SKIP,
                            repeat_action_probability=0.0, full_action_space=False)
        self.action_space = self.env.action_space
        self.observation_space = gym.spaces.Box(0, 255, (FRAME_STACK, IMG_SIZE, IMG_SIZE), np.uint8)
        self.frames = deque(maxlen=FRAME_STACK)
        self.max_steps = max_steps
        self.steps = 0
        self._seed = seed
        self._first_reset = True

    @property
    def n_actions(self):
        return int(self.action_space.n)

    def reset(self, seed=None, options=None):
        if self._first_reset:
            raw, info = self.env.reset(seed=self._seed if seed is None else seed)
            self._first_reset = False
        else:
            raw, info = self.env.reset()
        f = process_frame(raw, self.crop)
        self.last_frame = f
        self.frames.clear()
        for _ in range(FRAME_STACK):          # at the start, the "past" is the first frame repeated
            self.frames.append(f)
        self.steps = 0
        return np.stack(self.frames), info

    def step(self, action):
        raw, reward, term, trunc, info = self.env.step(int(action))
        f = process_frame(raw, self.crop)
        self.last_frame = f
        self.frames.append(f)
        self.steps += 1
        if self.max_steps is not None and self.steps >= self.max_steps:
            trunc = True
        return np.stack(self.frames), float(reward), term, trunc, info

    def close(self):
        self.env.close()


class RealVecEnv:
    """
    Several real games run one after another in a Python loop, with automatic reset.
    Used by the model-free baseline PPO. Counts every step in `total_steps`:
    this number is the 'real interaction budget'.
    """
    def __init__(self, game, n_envs, seed, device, max_steps=27000):
        self.envs = [PreprocessedAtari(game, seed=seed + i, max_steps=max_steps) for i in range(n_envs)]
        self.n_envs = n_envs
        self.n_actions = self.envs[0].n_actions
        self.device = device
        self.total_steps = 0
        self.ep_ret = np.zeros(n_envs)
        self.finished_returns = []
        self.obs = None

    def reset(self):
        self.obs = np.stack([e.reset()[0] for e in self.envs])
        return torch.as_tensor(self.obs, device=self.device)

    def step(self, actions):
        actions = actions.cpu().numpy()
        rewards = np.zeros(self.n_envs, dtype=np.float32)
        dones = np.zeros(self.n_envs, dtype=np.float32)
        for i, e in enumerate(self.envs):
            o, r, term, trunc, _ = e.step(actions[i])
            self.ep_ret[i] += r
            rewards[i] = np.sign(r)                 # reward clipping to {-1, 0, +1}
            if term or trunc:
                dones[i] = 1.0
                self.finished_returns.append(self.ep_ret[i])
                self.ep_ret[i] = 0
                o, _ = e.reset()
            self.obs[i] = o
        self.total_steps += self.n_envs
        return (torch.as_tensor(self.obs, device=self.device),
                torch.as_tensor(rewards, device=self.device),
                torch.as_tensor(dones, device=self.device))

    def pop_episode_returns(self):
        r, self.finished_returns = self.finished_returns, []
        return r
