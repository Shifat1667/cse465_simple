"""
PHASE 6 - Check that the learned environment is a valid Gymnasium environment and
run a short episode with random actions inside the imagined game.
Run:  python 08_test_learned_env.py --game Pong
"""
import argparse, os
import numpy as np, torch
from gymnasium.utils.env_checker import check_env
from src.data import EpisodeBuffer
from src.learned_env import LearnedAtariEnv, BatchedLearnedEnv
from src.world_model import WorldModel
from src.utils import DATA_DIR, MODEL_DIR, get_device


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--tag", default="")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    dev = get_device()
    ck = torch.load(os.path.join(MODEL_DIR, f"{a.game}_worldmodel{a.tag}.pt"), map_location=dev)
    model = WorldModel(ck["n_actions"], stochastic=ck["stochastic"]).to(dev); model.load_state_dict(ck["state"])
    buf = EpisodeBuffer.load(os.path.join(DATA_DIR, f"{a.game}_random_seed{a.seed}.npz"))
    env = LearnedAtariEnv(model, buf, ck["n_actions"], horizon=20, device=dev)
    check_env(env, skip_render_check=True)
    print("gymnasium check_env: PASSED (it is a valid Gymnasium environment)")
    obs, _ = env.reset(seed=0)
    total, steps, done = 0.0, 0, False
    while not done:
        obs, r, term, trunc, info = env.step(env.action_space.sample())
        total += r; steps += 1; done = term or trunc
    print(f"Random agent in the IMAGINED game: {steps} steps, imagined return {total:+.0f}, observation {obs.shape} {obs.dtype}")
    benv = BatchedLearnedEnv(model, buf, 64, 20, dev, ck["n_actions"])
    o = benv.reset()
    import time; t = time.time()
    for _ in range(20): benv.step(torch.randint(0, ck["n_actions"], (64,), device=dev))
    print(f"Batched imagination speed: {64*20/(time.time()-t):.0f} imagined steps/second (no Atari emulator involved)")
    print("LEARNED ENVIRONMENT OK")

if __name__ == "__main__":
    main()
