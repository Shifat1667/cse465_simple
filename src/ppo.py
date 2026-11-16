"""
MODULE 4/5 - PPO (Proximal Policy Optimization), written from scratch in PyTorch.

The SAME code is used for
  * the model-based agent (trained inside the learned environment), and
  * the baseline agent (trained directly in the real Atari game),
so the comparison is fair: same network, same hyper-parameters, only the environment differs.

How PPO works in one paragraph:
  The agent plays for a while and records (state, action, reward). We estimate for each
  action how much BETTER than expected it was (the "advantage", via GAE). Then we nudge the
  policy to make good actions more likely - but we clip the update so the new policy stays
  close to the old one (that is the "proximal" part), which keeps training stable.
"""
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn as nn
from torch.distributions import Categorical

from config import FRAME_STACK, IMG_SIZE


class ActorCritic(nn.Module):
    """Small CNN. Input (4,64,64) -> action probabilities (actor) + state value (critic)."""
    def __init__(self, n_actions):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(FRAME_STACK, 32, 5, 2), nn.ReLU(),    # 64 -> 30
            nn.Conv2d(32, 64, 3, 2), nn.ReLU(),             # 30 -> 14
            nn.Conv2d(64, 64, 3, 2), nn.ReLU(),             # 14 -> 6
            nn.Flatten())
        with torch.no_grad():
            n = self.conv(torch.zeros(1, FRAME_STACK, IMG_SIZE, IMG_SIZE)).shape[1]
        self.fc = nn.Sequential(nn.Linear(n, 256), nn.ReLU())
        self.pi = nn.Linear(256, n_actions)
        self.v = nn.Linear(256, 1)
        for m in self.modules():
            if isinstance(m, (nn.Conv2d, nn.Linear)):
                nn.init.orthogonal_(m.weight, np.sqrt(2))
                nn.init.zeros_(m.bias)
        nn.init.orthogonal_(self.pi.weight, 0.01)
        nn.init.orthogonal_(self.v.weight, 1.0)

    def forward(self, obs):
        x = obs.float() / 255.0 if obs.dtype == torch.uint8 else obs
        h = self.fc(self.conv(x))
        return self.pi(h), self.v(h).squeeze(-1)


@dataclass
class PPOConfig:
    lr: float = 2.5e-4
    gamma: float = 0.99
    gae_lambda: float = 0.95
    clip: float = 0.1
    ent_coef: float = 0.01
    vf_coef: float = 0.5
    max_grad_norm: float = 0.5
    epochs: int = 4
    minibatches: int = 4


class PPO:
    def __init__(self, policy, device, cfg=None):
        self.policy, self.device = policy, device
        self.cfg = cfg or PPOConfig()
        self.opt = torch.optim.Adam(policy.parameters(), lr=self.cfg.lr, eps=1e-5)

    @torch.no_grad()
    def collect(self, env, n_steps, obs):
        """Play n_steps in `env` (N parallel games) and compute advantages."""
        N = obs.shape[0]
        d = self.device
        b_obs = torch.zeros((n_steps, N) + tuple(obs.shape[1:]), dtype=torch.uint8, device=d)
        b_act = torch.zeros((n_steps, N), dtype=torch.long, device=d)
        b_logp = torch.zeros((n_steps, N), device=d)
        b_val = torch.zeros((n_steps, N), device=d)
        b_rew = torch.zeros((n_steps, N), device=d)
        b_done = torch.zeros((n_steps, N), device=d)
        for t in range(n_steps):
            logits, v = self.policy(obs)
            dist = Categorical(logits=logits)
            a = dist.sample()
            b_obs[t], b_act[t], b_logp[t], b_val[t] = obs, a, dist.log_prob(a), v
            obs, r, done = env.step(a)
            b_rew[t], b_done[t] = r, done
        _, last_v = self.policy(obs)
        adv = torch.zeros_like(b_rew)
        last = torch.zeros(N, device=d)
        for t in reversed(range(n_steps)):
            nextv = last_v if t == n_steps - 1 else b_val[t + 1]
            nonterm = 1.0 - b_done[t]
            delta = b_rew[t] + self.cfg.gamma * nextv * nonterm - b_val[t]
            last = delta + self.cfg.gamma * self.cfg.gae_lambda * nonterm * last
            adv[t] = last
        batch = dict(obs=b_obs.flatten(0, 1), act=b_act.flatten(), logp=b_logp.flatten(),
                     adv=adv.flatten(), ret=(adv + b_val).flatten())
        return batch, obs

    def update(self, batch):
        c = self.cfg
        n = batch["obs"].shape[0]
        mb = n // c.minibatches
        stats = []
        for _ in range(c.epochs):
            perm = torch.randperm(n, device=self.device)
            for i in range(c.minibatches):
                idx = perm[i * mb:(i + 1) * mb]
                logits, v = self.policy(batch["obs"][idx])
                dist = Categorical(logits=logits)
                logp = dist.log_prob(batch["act"][idx])
                ratio = (logp - batch["logp"][idx]).exp()
                adv = batch["adv"][idx]
                adv = (adv - adv.mean()) / (adv.std() + 1e-8)
                pg = -torch.min(ratio * adv, ratio.clamp(1 - c.clip, 1 + c.clip) * adv).mean()
                vl = 0.5 * ((v - batch["ret"][idx]) ** 2).mean()
                ent = dist.entropy().mean()
                loss = pg + c.vf_coef * vl - c.ent_coef * ent
                self.opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.policy.parameters(), c.max_grad_norm)
                self.opt.step()
                stats.append((pg.item(), vl.item(), ent.item()))
        s = np.mean(stats, 0)
        return dict(policy_loss=s[0], value_loss=s[1], entropy=s[2])

    def step(self, env, obs, n_steps):
        """One PPO iteration = collect experience, then learn from it."""
        if getattr(env, "fresh_start_each_rollout", False):
            obs = env.reset()
        batch, obs = self.collect(env, n_steps, obs)
        return obs, self.update(batch)
