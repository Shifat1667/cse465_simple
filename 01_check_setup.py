"""
PHASE 2 - Check that everything is installed and the Atari game runs.
Run:  python 01_check_setup.py --game Pong
"""
import argparse, time
import numpy as np
import torch, gymnasium, ale_py
from src.atari_env import PreprocessedAtari
from src.utils import ensure_dirs, RESULT_DIR
import os


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    a = p.parse_args()
    ensure_dirs()
    print(f"torch {torch.__version__} | gymnasium {gymnasium.__version__} | ale-py {ale_py.__version__}")
    print("GPU available:", torch.cuda.is_available(), "(not needed - CPU is fine)")
    env = PreprocessedAtari(a.game, seed=0)
    obs, _ = env.reset()
    print(f"Game: {a.game} | actions: {env.n_actions} | observation: {obs.shape} {obs.dtype}")
    t = time.time(); n = 0
    for _ in range(1000):
        obs, r, term, trunc, _ = env.step(env.action_space.sample()); n += 1
        if term or trunc: env.reset()
    print(f"Random play speed: {n/(time.time()-t):.0f} steps/second")
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(8, 2.3))
    for i in range(4):
        ax[i].imshow(obs[i], cmap="gray", vmin=0, vmax=255); ax[i].axis("off"); ax[i].set_title(f"frame t-{3-i}")
    path = os.path.join(RESULT_DIR, "observation_example.png")
    plt.tight_layout(); plt.savefig(path, dpi=120)
    print("Saved example of what the AI sees ->", path)
    print("\nSETUP OK")

if __name__ == "__main__":
    main()
