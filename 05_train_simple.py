"""
PHASES 6+7 - The SimPLe loop: train PPO inside the learned environment.

   repeat for each iteration:
     1. train the World Model on ALL real gameplay collected so far
     2. train PPO inside the World Model (imagined games, NO real interactions used)
     3. test the policy in the real game (for reporting only; not counted)
     4. let the current policy play the REAL game to collect more data (these steps ARE counted)

The total number of real interactions = init_steps (random data) + data collected in step 4.
Run:  python 05_train_simple.py --game Pong --preset standard --seed 0
Creates: results/Pong_simple_seed0.csv, models/Pong_simple_policy_seed0.pt
"""
import argparse, os, time
import numpy as np, torch
from config import PRESETS
from src.atari_env import PreprocessedAtari
from src.collect import collect_steps
from src.data import EpisodeBuffer
from src.learned_env import BatchedLearnedEnv
from src.ppo import ActorCritic, PPO
from src.utils import (ensure_dirs, DATA_DIR, MODEL_DIR, RESULT_DIR, CSVLogger, get_device,
                       seed_all, evaluate_policy, Timer)
from src.world_model import WorldModel, train_world_model, one_step_metrics


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--preset", default="standard", choices=list(PRESETS))
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--stochastic", action="store_true", help="use the discrete-latent world model")
    p.add_argument("--tag", default="")
    for k, v in PRESETS["standard"].items():
        p.add_argument(f"--{k}", type=type(v), default=None)
    a = p.parse_args()
    cfg = dict(PRESETS[a.preset])
    cfg.update({k: getattr(a, k) for k in cfg if getattr(a, k) is not None})
    print("Settings:", cfg)
    ensure_dirs(); seed_all(a.seed); dev = get_device()
    total = Timer()
    n_actions = PreprocessedAtari(a.game).n_actions

    # --- initial random data (reuse file from script 02 if its size matches) ---
    data_path = os.path.join(DATA_DIR, f"{a.game}_random_seed{a.seed}.npz")
    buf = None
    if os.path.exists(data_path):
        buf = EpisodeBuffer.load(data_path)
        if len(buf) != cfg["init_steps"]:
            buf = None
    if buf is None:
        buf, _ = collect_steps(a.game, cfg["init_steps"], a.seed)
    print(f"Initial random data: {len(buf)} real steps")

    model = WorldModel(n_actions, stochastic=a.stochastic).to(dev)
    policy = ActorCritic(n_actions).to(dev)
    ppo = PPO(policy, dev)
    log = CSVLogger(os.path.join(RESULT_DIR, f"{a.game}_simple{a.tag}_seed{a.seed}.csv"))
    n_it = cfg["iterations"]
    per_iter = (cfg["budget"] - cfg["init_steps"]) // max(1, n_it - 1)
    wm_time = ppo_time = 0.0

    for it in range(n_it):
        print(f"\n===== Iteration {it+1}/{n_it} | real steps so far: {len(buf)} =====")
        # 1. world model
        t = Timer()
        train, val = buf.split(0.1, a.seed + it)
        steps = cfg["wm_steps_first"] if it == 0 else cfg["wm_steps_next"]
        train_world_model(model, train, val, steps, cfg["wm_batch"], dev, unroll=cfg["wm_unroll"],
                          log_every=max(100, steps // 4))
        m = one_step_metrics(model, val, dev, n=1000)
        wm_time += t.elapsed()
        print(f"  WM validation: MSE {m['mse']:.5f} (copy-last {m['mse_copy_last_frame']:.5f}), "
              f"reward recall {m['reward_recall']:.2f}")

        # 2. PPO inside the imagined environment
        t = Timer()
        env = BatchedLearnedEnv(model, buf, cfg["n_sim_envs"], cfg["horizon"], dev, n_actions)
        obs = None
        for u in range(cfg["ppo_updates"]):
            obs, st = ppo.step(env, obs, cfg["horizon"])
            if (u + 1) % max(1, cfg["ppo_updates"] // 5) == 0:
                r = env.pop_episode_returns()
                print(f"  PPO-in-model update {u+1}/{cfg['ppo_updates']}: imagined return/{cfg['horizon']} steps "
                      f"{np.mean(r):+.2f}  entropy {st['entropy']:.2f}", flush=True)
        ppo_time += t.elapsed()

        # 3. real evaluation (reporting only)
        scores = evaluate_policy(policy, a.game, cfg["eval_episodes"], a.seed + 100 * it, dev)
        print(f"  REAL game score after this iteration: {scores.mean():+.2f} +- {scores.std():.2f}")
        log.log(dict(iteration=it + 1, real_steps=len(buf), eval_mean=scores.mean(), eval_std=scores.std(),
                     wm_mse=m["mse"], wm_mse_copy=m["mse_copy_last_frame"], wm_reward_recall=m["reward_recall"],
                     wm_reward_precision=m["reward_precision"],
                     wm_seconds=wm_time, ppo_seconds=ppo_time, total_seconds=total.elapsed()))

        # 4. collect more real data with the current policy
        if it < n_it - 1:
            collect_steps(a.game, per_iter, a.seed + 10 + it, policy=policy, device=dev, buffer=buf)

    torch.save(dict(policy=policy.state_dict(), wm=model.state_dict(), n_actions=n_actions),
               os.path.join(MODEL_DIR, f"{a.game}_simple{a.tag}_policy_seed{a.seed}.pt"))
    print(f"\nDONE. Real interactions used: {len(buf)} | total time {total.elapsed()/60:.1f} min")

if __name__ == "__main__":
    main()
