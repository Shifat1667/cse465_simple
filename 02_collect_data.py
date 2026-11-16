"""
PHASE 3 - Play the real game with random actions and save the gameplay dataset.
Run:  python 02_collect_data.py --game Pong --steps 10000
Creates: data/Pong_random.npz   and   results/Pong_random_baseline.json
"""
import argparse, os
import numpy as np
from src.collect import collect_steps
from src.utils import ensure_dirs, DATA_DIR, RESULT_DIR, save_json, seed_all


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--steps", type=int, default=10000, help="real interactions to collect")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    ensure_dirs(); seed_all(a.seed)
    buf, scores = collect_steps(a.game, a.steps, a.seed)
    path = os.path.join(DATA_DIR, f"{a.game}_random_seed{a.seed}.npz")
    buf.save(path)
    c = buf.reward_counts()
    print(f"Collected {len(buf)} transitions in {len(buf.episodes)} episodes -> {path}")
    print(f"Reward counts  (-1: {c[0]}, 0: {c[1]}, +1: {c[2]})")
    if scores:
        print(f"Random-policy score: {np.mean(scores):.2f} +- {np.std(scores):.2f} over {len(scores)} finished games")
        save_json(dict(game=a.game, mean=float(np.mean(scores)), std=float(np.std(scores)),
                       n_episodes=len(scores), scores=scores),
                  os.path.join(RESULT_DIR, f"{a.game}_random_baseline.json"))
    print("DATA COLLECTION OK")

if __name__ == "__main__":
    main()
