"""
PHASE 8 - Normal model-free PPO, trained directly in the real Atari game.
Same network and PPO settings as script 05. Every training step counts toward the budget.
Run:  python 06_train_baseline_ppo.py --game Pong --preset standard --seed 0
Creates: results/Pong_baseline_seed0.csv
"""
import argparse, os
import numpy as np, torch
from config import PRESETS
from src.atari_env import RealVecEnv, PreprocessedAtari
from src.ppo import ActorCritic, PPO
from src.utils import ensure_dirs, MODEL_DIR, RESULT_DIR, CSVLogger, get_device, seed_all, evaluate_policy, Timer


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--preset", default="standard", choices=list(PRESETS))
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--n_envs", type=int, default=8)
    p.add_argument("--n_steps", type=int, default=125, help="steps per env per update (8 envs x 125 = 1000 real steps per update)")
    p.add_argument("--budget", type=int, default=None)
    p.add_argument("--baseline_eval_every", type=int, default=None)
    p.add_argument("--eval_episodes", type=int, default=None)
    a = p.parse_args()
    cfg = dict(PRESETS[a.preset])
    for k in ("budget", "baseline_eval_every", "eval_episodes"):
        if getattr(a, k) is not None: cfg[k] = getattr(a, k)
    print("Settings:", {k: cfg[k] for k in ("budget", "baseline_eval_every", "eval_episodes")})
    ensure_dirs(); seed_all(a.seed); dev = get_device()
    env = RealVecEnv(a.game, a.n_envs, a.seed, dev)
    policy = ActorCritic(env.n_actions).to(dev)
    ppo = PPO(policy, dev)
    log = CSVLogger(os.path.join(RESULT_DIR, f"{a.game}_baseline_seed{a.seed}.csv"))
    timer, obs, next_eval, eval_time = Timer(), env.reset(), 0, 0.0
    recent = []
    while True:
        if env.total_steps >= next_eval:                      # evaluate at 0, 5000, 10000, ... real steps
            t = Timer()
            sc = evaluate_policy(policy, a.game, cfg["eval_episodes"], a.seed + 100 + next_eval, dev)
            eval_time += t.elapsed()
            tr = np.mean(recent[-10:]) if recent else float("nan")
            print(f"real steps {env.total_steps:7d} | eval score {sc.mean():+.2f} +- {sc.std():.2f} | "
                  f"recent training-game score {tr:+.2f} | {timer.elapsed()/60:.1f} min", flush=True)
            log.log(dict(real_steps=env.total_steps, eval_mean=sc.mean(), eval_std=sc.std(),
                         train_score=tr, total_seconds=timer.elapsed() - eval_time))
            next_eval += cfg["baseline_eval_every"]
        if env.total_steps >= cfg["budget"]:
            break
        obs, _ = ppo.step(env, obs, a.n_steps)
        recent += env.pop_episode_returns()
    torch.save(policy.state_dict(), os.path.join(MODEL_DIR, f"{a.game}_baseline_policy_seed{a.seed}.pt"))
    print(f"DONE. Real interactions used: {env.total_steps}")

if __name__ == "__main__":
    main()
