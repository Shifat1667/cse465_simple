"""
The gameplay dataset ("replay buffer") used to train the world model.

We store whole episodes:  frames (T+1 images), actions (T), rewards (T).
A training example for step t is
    input  = frames t-3..t  (4 frames; at the start of an episode the first frame is repeated)
             + action a_t
    target = frame t+1  and  reward r_t
"""
import numpy as np
import torch
from config import FRAME_STACK


class EpisodeBuffer:
    def __init__(self):
        self.episodes = []          # list of (frames uint8 (T+1,H,W), actions int (T), rewards int8 (T))
        self._built = False

    # ---------- adding / saving ----------
    def add_episode(self, frames, actions, rewards):
        frames = np.asarray(frames, dtype=np.uint8)
        actions = np.asarray(actions, dtype=np.int64)
        rewards = np.sign(np.asarray(rewards)).astype(np.int8)     # clip to -1/0/+1
        assert len(frames) == len(actions) + 1 == len(rewards) + 1
        if len(actions) == 0:
            return
        self.episodes.append((frames, actions, rewards))
        self._built = False

    def __len__(self):               # number of transitions (= real interactions stored)
        return sum(len(e[1]) for e in self.episodes)

    def save(self, path):
        np.savez_compressed(
            path,
            frames=np.concatenate([e[0] for e in self.episodes]),
            actions=np.concatenate([e[1] for e in self.episodes]),
            rewards=np.concatenate([e[2] for e in self.episodes]),
            ep_len=np.array([len(e[1]) for e in self.episodes]))

    @classmethod
    def load(cls, path):
        d = np.load(path)
        buf = cls()
        fo = ao = 0
        for T in d["ep_len"]:
            buf.add_episode(d["frames"][fo:fo + T + 1], d["actions"][ao:ao + T], d["rewards"][ao:ao + T])
            fo += T + 1
            ao += T
        return buf

    def split(self, val_frac=0.1, seed=0):
        """Split by whole episodes (never mix one episode into both sets)."""
        rng = np.random.RandomState(seed)
        n = len(self.episodes)
        n_val = max(1, int(round(n * val_frac))) if n > 1 else 0
        val_ids = set(rng.choice(n, n_val, replace=False).tolist()) if n_val else set()
        tr, va = EpisodeBuffer(), EpisodeBuffer()
        for i, e in enumerate(self.episodes):
            (va if i in val_ids else tr).episodes.append(e)
        if n_val == 0:
            va.episodes = list(tr.episodes)
        return tr, va

    # ---------- index tables ----------
    def build(self):
        frames, acts, rews, t_frame, t_first, t_remain, t_ep = [], [], [], [], [], [], []
        off = 0
        for f, a, r in self.episodes:
            T = len(a)
            frames.append(f); acts.append(a); rews.append(r)
            t_frame.append(off + np.arange(T))
            t_first.append(np.full(T, off))
            t_remain.append(T - np.arange(T))
            t_ep.append(np.full(T, len(t_ep)))
            off += T + 1
        self.frames = np.concatenate(frames)
        self.actions = np.concatenate(acts)
        self.rewards = np.concatenate(rews)
        self.t_frame = np.concatenate(t_frame)
        self.t_first = np.concatenate(t_first)
        self.t_remain = np.concatenate(t_remain)       # transitions left in the episode, incl. this one
        self.t_ep = np.concatenate(t_ep)
        self.nz_idx = np.where(self.rewards != 0)[0]   # steps where a reward happened
        self._built = True

    def _stack_idx(self, k):
        offs = np.arange(-(FRAME_STACK - 1), 1)
        idx = self.t_frame[k][:, None] + offs[None, :]
        return np.maximum(idx, self.t_first[k][:, None])

    # ---------- sampling ----------
    def sample_batch(self, batch_size, device, rng=np.random):
        if not self._built:
            self.build()
        k = rng.randint(0, len(self.actions), size=batch_size)
        stack = self.frames[self._stack_idx(k)]                   # (B,4,H,W)
        nxt = self.frames[self.t_frame[k] + 1]                    # (B,H,W)
        to = lambda x, dt=None: torch.as_tensor(x, device=device, dtype=dt)
        return (to(stack).float() / 255.0, to(self.actions[k]),
                to(nxt).float().unsqueeze(1) / 255.0, to(self.rewards[k].astype(np.int64) + 1))

    def sample_sequence_batch(self, batch_size, K, device, rng=np.random, reward_frac=0.3):
        """
        K-step training sequences. `reward_frac` of the batch is chosen so that the window
        contains a reward event (rewards are very rare, so the reward head would otherwise
        just learn to always say 0).
        Returns stack (B,4,H,W) float, actions (B,K), next frames (B,K,H,W) float, rewards (B,K) in {0,1,2}.
        """
        if not self._built:
            self.build()
        valid = np.where(self.t_remain >= K)[0]
        k = valid[rng.randint(0, len(valid), size=batch_size)]
        n_rw = int(batch_size * reward_frac) if len(self.nz_idx) else 0
        if n_rw:
            j = self.nz_idx[rng.randint(0, len(self.nz_idx), size=n_rw)]
            cand = j - rng.randint(0, K, size=n_rw)
            cand = np.clip(cand, 0, len(self.actions) - 1)
            ok = (self.t_ep[cand] == self.t_ep[j]) & (self.t_remain[cand] >= K)
            k[:n_rw] = np.where(ok, cand, k[:n_rw])
        steps = np.arange(K)
        stack = self.frames[self._stack_idx(k)]
        acts = self.actions[k[:, None] + steps]
        rews = self.rewards[k[:, None] + steps].astype(np.int64) + 1
        nxt = self.frames[self.t_frame[k][:, None] + 1 + steps]
        to = lambda x: torch.as_tensor(x, device=device)
        return to(stack).float() / 255.0, to(acts), to(nxt).float() / 255.0, to(rews)

    def sample_start_states(self, n, device, rng=np.random):
        """Random real 4-frame states (uint8) used as starting points of imagined games."""
        if not self._built:
            self.build()
        k = rng.randint(0, len(self.actions), size=n)
        return torch.as_tensor(self.frames[self._stack_idx(k)], device=device)

    def sample_sequences(self, n, horizon, device, rng=np.random):
        """n real sequences of `horizon` steps (for open-loop prediction tests)."""
        if not self._built:
            self.build()
        ok = np.where(self.t_remain >= horizon)[0]
        k = rng.choice(ok, size=min(n, len(ok)), replace=False)
        start = torch.as_tensor(self.frames[self._stack_idx(k)], device=device)           # (n,4,H,W)
        steps = np.arange(horizon)
        acts = self.actions[k[:, None] + steps[None, :]]                                  # (n,h)
        rews = self.rewards[k[:, None] + steps[None, :]]
        fidx = self.t_frame[k][:, None] + 1 + steps[None, :]
        real = self.frames[fidx]                                                          # (n,h,H,W)
        return (start, torch.as_tensor(acts, device=device),
                torch.as_tensor(real, device=device), torch.as_tensor(rews, device=device))

    def reward_counts(self):
        if not self._built:
            self.build()
        return np.array([(self.rewards == v).sum() for v in (-1, 0, 1)])
