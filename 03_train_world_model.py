"""
PHASE 4 - Train the World Model on the random gameplay data.
Run:  python 03_train_world_model.py --game Pong --steps 4000
      add --stochastic to use the discrete-latent (uncertainty-aware) version
Creates: models/Pong_worldmodel.pt
"""
import argparse, os, time
import torch
from src.data import EpisodeBuffer
from src.world_model import WorldModel, train_world_model, one_step_metrics
from src.atari_env import PreprocessedAtari
from src.utils import ensure_dirs, DATA_DIR, MODEL_DIR, RESULT_DIR, get_device, save_json, seed_all


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--data", default=None)
    p.add_argument("--steps", type=int, default=4000, help="number of training updates")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--lr", type=float, default=3e-4)
    p.add_argument("--unroll", type=int, default=4, help="steps the model must predict from its own outputs while training")
    p.add_argument("--stochastic", action="store_true")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--tag", default="")
    a = p.parse_args()
    ensure_dirs(); seed_all(a.seed)
    dev = get_device(); print("device:", dev)
    path = a.data or os.path.join(DATA_DIR, f"{a.game}_random_seed{a.seed}.npz")
    buf = EpisodeBuffer.load(path)
    train, val = buf.split(0.1, a.seed)
    print(f"train: {len(train)} transitions ({len(train.episodes)} games) | val: {len(val)} ({len(val.episodes)} games)")
    n_actions = PreprocessedAtari(a.game).n_actions
    model = WorldModel(n_actions, stochastic=a.stochastic).to(dev)
    print(f"World model parameters: {sum(p.numel() for p in model.parameters())/1e6:.2f} M")
    t0 = time.time()
    train_world_model(model, train, val, a.steps, a.batch, dev, lr=a.lr, unroll=a.unroll)
    secs = time.time() - t0
    m = one_step_metrics(model, val, dev)
    m["train_seconds"] = secs
    print("\nValidation metrics (held-out games):")
    for k, v in m.items(): print(f"  {k:32s} {v:.5f}")
    out = os.path.join(MODEL_DIR, f"{a.game}_worldmodel{a.tag}.pt")
    torch.save(dict(state=model.state_dict(), n_actions=n_actions, stochastic=a.stochastic), out)
    save_json(m, os.path.join(RESULT_DIR, f"{a.game}_wm_onestep{a.tag}.json"))
    print("Saved ->", out, "\nWORLD MODEL TRAINING OK")

if __name__ == "__main__":
    main()
