"""
PHASE 5 - Does the World Model really predict the game?
 * one-step accuracy vs. the trivial "copy the last frame" guess
 * multi-step ("dreaming") accuracy: error growth over 1..50 imagined steps
 * a picture comparing REAL frames with IMAGINED frames
Run:  python 04_evaluate_world_model.py --game Pong
Creates: results/Pong_wm_quality.png, results/Pong_wm_multistep.json
"""
import argparse, os
import numpy as np, torch
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.data import EpisodeBuffer
from src.world_model import WorldModel, open_loop_rollout, one_step_metrics
from src.utils import DATA_DIR, MODEL_DIR, RESULT_DIR, get_device, save_json, seed_all


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--model", default=None)
    p.add_argument("--data", default=None)
    p.add_argument("--horizon", type=int, default=50)
    p.add_argument("--n", type=int, default=64, help="number of test sequences")
    p.add_argument("--tag", default="")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    seed_all(a.seed); dev = get_device()
    ck = torch.load(a.model or os.path.join(MODEL_DIR, f"{a.game}_worldmodel{a.tag}.pt"), map_location=dev)
    model = WorldModel(ck["n_actions"], stochastic=ck["stochastic"]).to(dev)
    model.load_state_dict(ck["state"]); model.eval()
    buf = EpisodeBuffer.load(a.data or os.path.join(DATA_DIR, f"{a.game}_random_seed{a.seed}.npz"))
    _, val = buf.split(0.1, a.seed)          # same split as training (same seed) -> held-out games
    val.build()
    H = a.horizon
    while H > 5 and (val.t_remain >= H).sum() < 10:
        H //= 2
    print(f"Using horizon {H} on held-out games")
    ones = one_step_metrics(model, val, dev)
    print("One-step:", {k: round(v, 5) for k, v in ones.items()})

    start, acts, real, rews = val.sample_sequences(a.n, H, dev)
    pred, prew = open_loop_rollout(model, start, acts, dev)
    real_f, pred_f = real.float() / 255, pred.float() / 255
    mse = ((pred_f - real_f) ** 2).mean((0, 2, 3)).cpu().numpy()
    last = start[:, -1:].float().cpu() / 255                       # "nothing ever moves" guess
    mse_copy = ((last - real_f.cpu()) ** 2).mean((0, 2, 3)).numpy()
    # error on the pixels that matter: ball + paddles (anything that is not the grey background).
    # A model that dreams an EMPTY board gets a low all-pixel MSE, but a high object-pixel MSE.
    bg = real_f.flatten().mode().values
    obj = ((real_f - bg).abs() > 0.05)
    def obj_mse(x):
        x = x.to(obj.device); e = ((x - real_f) ** 2 * obj).sum((0, 2, 3)); return (e / obj.sum((0, 2, 3)).clamp(min=1)).cpu().numpy()
    omse, omse_copy = obj_mse(pred_f), obj_mse(last.expand_as(real_f))
    nz = rews != 0
    rew_recall = ((prew == rews) & nz).sum().item() / max(1, nz.sum().item())
    rew_acc = (prew == rews).float().mean().item()
    print(f"Multi-step reward accuracy {rew_acc:.3f}; recall of non-zero rewards {rew_recall:.3f}")
    for k in sorted({1, 5, 10, 25, H}):
        if k <= H: print(f"  step {k:3d}: all-pixel MSE model {mse[k-1]:.5f} / copy-last {mse_copy[k-1]:.5f} | OBJECT-pixel MSE model {omse[k-1]:.4f} / copy-last {omse_copy[k-1]:.4f}")
    save_json(dict(one_step=ones, horizon=H, mse_by_step=mse.tolist(), copy_mse_by_step=mse_copy.tolist(), object_mse_by_step=omse.tolist(), object_copy_mse_by_step=omse_copy.tolist(),
                   open_loop_reward_accuracy=rew_acc, open_loop_reward_recall=rew_recall),
              os.path.join(RESULT_DIR, f"{a.game}_wm_multistep{a.tag}.json"))

    # ---- figure 1: error vs. imagined steps ; figure 2: real vs imagined frames
    shown = sorted({0, min(4, H-1), min(9, H-1), min(24, H-1), H - 1})
    fig = plt.figure(figsize=(2 * len(shown) + 1, 7))
    gs = fig.add_gridspec(4, len(shown), height_ratios=[1.2, 1, 1, 1])
    ax = fig.add_subplot(gs[0, :])
    ax.plot(range(1, H + 1), omse, label="World Model (imagining)")
    ax.plot(range(1, H + 1), omse_copy, "--", label="Just copy last real frame")
    ax.set_xlabel("imagined steps"); ax.set_ylabel("MSE on ball+paddle pixels"); ax.legend(); ax.set_title("Prediction error on game objects vs. imagination length")
    for j, s in enumerate(shown):
        for r, (img, name) in enumerate([(real[0, s], "REAL"), (pred[0, s], "IMAGINED"),
                                         ((pred[0, s].float() - real[0, s].float()).abs(), "|difference|")]):
            b = fig.add_subplot(gs[r + 1, j]); b.imshow(img.cpu().numpy(), cmap="gray", vmin=0, vmax=255); b.axis("off")
            if j == 0: b.set_title(name, loc="left", fontsize=8)
            else: b.set_title(f"step {s+1}" if r == 0 else "", fontsize=8)
            if j == 0 and r == 0: b.set_title(f"REAL  (step {s+1})", loc="left", fontsize=8)
    plt.tight_layout()
    out = os.path.join(RESULT_DIR, f"{a.game}_wm_quality{a.tag}.png")
    plt.savefig(out, dpi=130); print("Saved ->", out)

if __name__ == "__main__":
    main()
