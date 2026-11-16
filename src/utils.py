"""Small helper functions used everywhere."""
import csv, json, os, random, time
import numpy as np
import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
MODEL_DIR = os.path.join(ROOT, "models")
RESULT_DIR = os.path.join(ROOT, "results")


def ensure_dirs():
    for d in (DATA_DIR, MODEL_DIR, RESULT_DIR):
        os.makedirs(d, exist_ok=True)


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def get_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def save_json(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)


def load_json(path):
    with open(path) as f:
        return json.load(f)


class CSVLogger:
    """Appends one dict per row to a CSV file (header written automatically)."""
    def __init__(self, path):
        self.path = path
        self.fields = None
        if os.path.exists(path):
            os.remove(path)

    def log(self, row):
        new = self.fields is None
        if new:
            self.fields = list(row.keys())
        with open(self.path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=self.fields)
            if new:
                w.writeheader()
            w.writerow(row)


class Timer:
    def __init__(self):
        self.t0 = time.time()

    def elapsed(self):
        return time.time() - self.t0


@torch.no_grad()
def evaluate_policy(policy, game, n_episodes, seed, device, max_steps=4000):
    """
    Play `n_episodes` full games in the REAL Atari environment and return the scores.
    All games run side by side so the network can process them in one batch (faster).
    These evaluation games are only used for *reporting* and are NOT counted as
    training interactions (same rule for both methods).
    """
    from src.atari_env import PreprocessedAtari
    envs = [PreprocessedAtari(game, seed=seed + 1000 + i, max_steps=max_steps)
            for i in range(n_episodes)]
    obs = np.stack([e.reset()[0] for e in envs])
    active = np.ones(n_episodes, dtype=bool)
    scores = np.zeros(n_episodes)
    was_training = policy.training
    policy.eval()
    while active.any():
        x = torch.as_tensor(obs, device=device)
        logits, _ = policy(x)
        actions = torch.distributions.Categorical(logits=logits).sample().cpu().numpy()
        for i, e in enumerate(envs):
            if not active[i]:
                continue
            o, r, term, trunc, _ = e.step(int(actions[i]))
            obs[i] = o
            scores[i] += r
            if term or trunc:
                active[i] = False
    policy.train(was_training)
    for e in envs:
        e.close()
    return scores
