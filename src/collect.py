"""Play the REAL game and record (frame, action, reward) into an EpisodeBuffer."""
import numpy as np
import torch

from src.atari_env import PreprocessedAtari
from src.data import EpisodeBuffer


@torch.no_grad()
def collect_steps(game, n_steps, seed, policy=None, device="cpu", buffer=None, max_ep_steps=27000):
    """
    Collect exactly `n_steps` real interactions.
    policy=None -> uniformly random actions; otherwise sample actions from the PPO policy.
    Returns (buffer, list of finished-episode scores).
    """
    buffer = buffer if buffer is not None else EpisodeBuffer()
    env = PreprocessedAtari(game, seed=seed, max_steps=max_ep_steps)
    rng = np.random.RandomState(seed)
    scores, steps = [], 0
    while steps < n_steps:
        obs, _ = env.reset()
        frames, acts, rews, score = [env.last_frame], [], [], 0.0
        while steps < n_steps:
            if policy is None:
                a = rng.randint(env.n_actions)
            else:
                logits, _ = policy(torch.as_tensor(obs[None], device=device))
                a = int(torch.distributions.Categorical(logits=logits).sample().item())
            obs, r, term, trunc, _ = env.step(a)
            frames.append(env.last_frame); acts.append(a); rews.append(r)
            score += r
            steps += 1
            if term or trunc:
                scores.append(score)
                break
        buffer.add_episode(np.stack(frames), acts, rews)     # a cut-off last episode is kept too
    env.close()
    return buffer, scores
